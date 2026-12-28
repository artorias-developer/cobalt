#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Resource caching of the Redis client: items, pages, versions and tags.

The Lua scripts are the logic under test, so most tests need a real Redis: they run only when `TEST_REDIS_URL`
points to a disposable Redis database (it is flushed before every test), for example
`docker run --rm -p 127.0.0.1:16399:6379 redis:8.12.2-alpine` and `TEST_REDIS_URL=redis://127.0.0.1:16399/0`.
"""

from os import getenv
from typing import List
from unittest.mock import AsyncMock, create_autospec

import pytest

from application.contracts.loggers import AbstractLogger
from application.dtos.base import BaseDto
from infrastructure.clients.caches.redis import RedisClient

REDIS_URL = getenv("TEST_REDIS_URL")

requires_redis = pytest.mark.skipif(not REDIS_URL, reason="TEST_REDIS_URL is not set")

VERSION_KEY = "items:version"
ITEM_KEY = "items:item:id:1"
TAG_KEY = "items:tag:group:7"
PAGE_KEY = "items:page:{version}:{page}"


class ItemDto(BaseDto):
    id: int
    name: str


class Loader:
    """
    Counts loads and returns a new name every time, so a test sees whether a value came from the cache.
    """
    calls: int

    def __init__(self):
        self.calls = 0

    async def __call__(self) -> ItemDto:
        self.calls += 1
        return ItemDto(id=1, name=f"load-{self.calls}")


@pytest.fixture
async def client() -> RedisClient:
    cache = RedisClient(
        logger=create_autospec(AbstractLogger, instance=True),
        redis_url=REDIS_URL
    )
    await cache.initialize()
    await cache._redis_client.flushdb()

    yield cache

    await cache.close()


async def _get_item(client: RedisClient, load: Loader, tags: List[str] = None) -> ItemDto:
    cache_entry = await client.get_item(
        key=ITEM_KEY,
        version_key=VERSION_KEY,
        dto_type=ItemDto
    )

    if cache_entry.value is not None:
        return cache_entry.value

    item = await load()

    await client.set_item(
        entry=cache_entry,
        value=item,
        expire=60,
        tags=tags
    )

    return item


async def _get_page(client: RedisClient, load: Loader) -> ItemDto:
    cache_entry = await client.get_page(
        key_template=PAGE_KEY,
        key_values={"page": 1},
        version_key=VERSION_KEY,
        dto_type=ItemDto
    )

    if cache_entry.value is not None:
        return cache_entry.value

    page = await load()

    await client.set_page(
        entry=cache_entry,
        value=page,
        expire=60
    )

    return page


@requires_redis
class TestItems:
    async def test_loads_once_then_reads_cache(self, client):
        load = Loader()

        first = await _get_item(client, load)
        second = await _get_item(client, load)

        assert first == second == ItemDto(id=1, name="load-1")
        assert load.calls == 1

    async def test_invalidated_key_is_loaded_again(self, client):
        load = Loader()
        await _get_item(client, load)

        await client.invalidate(keys=[ITEM_KEY])

        assert (await _get_item(client, load)).name == "load-2"

    async def test_invalidated_tag_deletes_registered_items(self, client):
        load = Loader()
        await _get_item(client, load, tags=[TAG_KEY])

        await client.invalidate(tags=[TAG_KEY])

        assert (await _get_item(client, load, tags=[TAG_KEY])).name == "load-2"
        assert await client._redis_client.smembers(TAG_KEY) == {ITEM_KEY.encode()}

    async def test_tag_expires_with_its_items(self, client):
        await _get_item(client, Loader(), tags=[TAG_KEY])

        assert 0 < await client._redis_client.ttl(TAG_KEY) <= 60

    async def test_value_loaded_before_a_concurrent_write_is_not_cached(self, client):
        calls = Loader()

        async def load_with_concurrent_write() -> ItemDto:
            item = await calls()
            await client.invalidate(keys=[ITEM_KEY], version_keys=[VERSION_KEY])
            return item

        await _get_item(client, load_with_concurrent_write)

        assert await client._redis_client.get(ITEM_KEY) is None


@requires_redis
class TestPages:
    async def test_loads_once_then_reads_cache(self, client):
        load = Loader()

        await _get_page(client, load)
        cached = await _get_page(client, load)

        assert cached.name == "load-1"
        assert load.calls == 1

    async def test_new_version_drops_old_pages(self, client):
        load = Loader()
        await _get_page(client, load)

        await client.invalidate(version_keys=[VERSION_KEY])

        assert (await _get_page(client, load)).name == "load-2"

    async def test_page_key_contains_current_version(self, client):
        await _get_page(client, Loader())
        version = (await client._redis_client.get(VERSION_KEY)).decode()

        assert await client._redis_client.exists(f"items:page:{version}:1")

    async def test_placeholder_in_a_value_is_plain_text(self, client):
        entry = await client.get_page(
            key_template=PAGE_KEY,
            key_values={"page": "{version}"},
            version_key=VERSION_KEY,
            dto_type=ItemDto
        )

        assert entry.key == f"items:page:{entry.version}:{{version}}"


@requires_redis
class TestPlainValues:
    async def test_set_get_delete(self, client):
        await client.set(key="session:abc", value="8", expire=60)

        assert await client.get(key="session:abc") == b"8"

        await client.delete(keys="session:abc")

        assert await client.get(key="session:abc") is None

    async def test_get_prolongs_the_value_only_when_asked(self, client):
        await client.set(key="session:abc", value="8", expire=60)

        assert await client.get(key="session:abc") == b"8"
        assert await client._redis_client.ttl("session:abc") <= 60

        assert await client.get(key="session:abc", expire=600) == b"8"
        assert await client._redis_client.ttl("session:abc") > 60


@requires_redis
class TestClear:
    async def test_deletes_everything_except_kept_prefixes(self, client):
        load = Loader()
        await _get_item(client, load, tags=[TAG_KEY])
        await client._redis_client.mset({f"items:item:id:{index}": "x" for index in range(2, 5000)})
        await client.set(key="session:abc", value="8", expire=60)
        await client.set(key="other:session:abc", value="8", expire=60)

        await client.clear(kept_prefixes=["session:"], raise_on_error=True)

        assert await client._redis_client.keys() == [b"session:abc"]
        assert 0 < await client._redis_client.ttl("session:abc") <= 60
        assert (await _get_item(client, load)).name == "load-2"

    async def test_deletes_everything_by_default(self, client):
        await client.set(key="session:abc", value="8", expire=60)

        await client.clear(raise_on_error=True)

        assert await client._redis_client.dbsize() == 0


class TestWithoutRedis:
    async def test_read_error_is_a_miss_that_is_never_written(self):
        cache = RedisClient(
            logger=create_autospec(AbstractLogger, instance=True),
            redis_url="redis://unused"
        )
        cache._read_item_script = AsyncMock(side_effect=ConnectionError("down"))
        cache._write_item_script = AsyncMock()

        result = await _get_item(cache, Loader())

        assert result.name == "load-1"
        cache._write_item_script.assert_not_awaited()
        cache.logger.exception.assert_called_once()

    def test_format_key_requires_every_placeholder(self):
        cache = RedisClient(
            logger=create_autospec(AbstractLogger, instance=True),
            redis_url="redis://unused"
        )

        assert cache.format_key(template="users:item:id:{user_id}", user_id=3) == "users:item:id:3"

        with pytest.raises(KeyError):
            cache.format_key(template="users:item:id:{user_id}")
