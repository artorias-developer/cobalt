#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from secrets import token_hex
from typing import Optional, Any, Union, Iterable, Type, Dict

from redis.asyncio import Redis
from redis.commands.core import AsyncScript

from domain.exceptions import UnexpectedError
from application.contracts.clients import AbstractCacheClient
from application.clients.caches.shared import CacheEntry, DtoType
from application.contracts.loggers import AbstractLogger


class RedisClient(AbstractCacheClient):
    """
    Redis client.

    Resource caching runs as Lua scripts, so every step is atomic and takes one round trip; reads and writes never scan
    the keyspace. Versions are random tokens, so a version that disappears (cache cleared, Redis restarted) is never
    replaced by a value an old page key was built with.
    """
    _VERSION_TOKEN_BYTES = 16
    _VERSION_PLACEHOLDER = "{version}"
    _CONNECT_TIMEOUT_SECONDS = 5
    _REQUEST_TIMEOUT_SECONDS = 10

    _READ_ITEM_SCRIPT = """
        local version = redis.call("GET", KEYS[2])

        if not version then
            version = ARGV[1]
            redis.call("SET", KEYS[2], version)
        end

        return {redis.call("GET", KEYS[1]), version}
    """

    # The page key contains the version, so it is only known inside the script.
    _READ_PAGE_SCRIPT = """
        local version = redis.call("GET", KEYS[1])

        if not version then
            version = ARGV[1]
            redis.call("SET", KEYS[1], version)
        end

        return {redis.call("GET", ARGV[2] .. version .. ARGV[3]), version}
    """

    _WRITE_ITEM_SCRIPT = """
        if redis.call("GET", KEYS[2]) ~= ARGV[3] then
            return 0
        end

        local expire = tonumber(ARGV[2])
        redis.call("SET", KEYS[1], ARGV[1], "EX", expire)

        for index = 3, #KEYS do
            redis.call("SADD", KEYS[index], KEYS[1])

            if redis.call("TTL", KEYS[index]) < expire then
                redis.call("EXPIRE", KEYS[index], expire)
            end
        end

        return 1
    """

    _INVALIDATE_SCRIPT = """
        local keys_count = tonumber(ARGV[1])
        local tags_count = tonumber(ARGV[2])

        for index = 1, keys_count do
            redis.call("DEL", KEYS[index])
        end

        for index = keys_count + 1, keys_count + tags_count do
            for _, member in ipairs(redis.call("SMEMBERS", KEYS[index])) do
                redis.call("DEL", member)
            end

            redis.call("DEL", KEYS[index])
        end

        for index = keys_count + tags_count + 1, #KEYS do
            redis.call("SET", KEYS[index], ARGV[index - keys_count - tags_count + 2])
        end

        return 1
    """

    # Atomic, so a value written meanwhile never stays without the tag that invalidates it.
    _CLEAR_SCRIPT = """
        local cursor = "0"

        repeat
            local page = redis.call("SCAN", cursor, "COUNT", 1000)
            cursor = page[1]

            for _, key in ipairs(page[2]) do
                local kept = false

                for _, prefix in ipairs(ARGV) do
                    if string.sub(key, 1, #prefix) == prefix then
                        kept = true
                    end
                end

                if not kept then
                    redis.call("UNLINK", key)
                end
            end
        until cursor == "0"

        return 1
    """

    _redis_client: Redis
    _read_item_script: AsyncScript
    _read_page_script: AsyncScript
    _write_item_script: AsyncScript
    _invalidate_script: AsyncScript
    _clear_script: AsyncScript

    logger: AbstractLogger
    redis_url: str

    def __init__(
        self,
        logger: AbstractLogger,
        redis_url: str
    ):
        self.logger = logger
        self.redis_url = redis_url

        # Nothing is sent here: the client connects at the first command. Without the timeouts a hung Redis would block
        # every request that reads the session.
        self._redis_client = Redis.from_url(
            url=redis_url,
            socket_connect_timeout=self._CONNECT_TIMEOUT_SECONDS,
            socket_timeout=self._REQUEST_TIMEOUT_SECONDS
        )
        self._read_item_script = self._redis_client.register_script(self._READ_ITEM_SCRIPT)
        self._read_page_script = self._redis_client.register_script(self._READ_PAGE_SCRIPT)
        self._write_item_script = self._redis_client.register_script(self._WRITE_ITEM_SCRIPT)
        self._invalidate_script = self._redis_client.register_script(self._INVALIDATE_SCRIPT)
        self._clear_script = self._redis_client.register_script(self._CLEAR_SCRIPT)

    async def initialize(self) -> None:
        """
        Check the connection to Redis. Should be called on application startup if the client isn't used as an async
        context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        try:
            await self._redis_client.ping()
        except Exception:
            await self._redis_client.aclose()
            raise

    async def close(self) -> None:
        """
        Close the connection to Redis and free its connection pool. Should be called on application shutdown if the
        client wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self._redis_client.aclose()

    def _new_version(self) -> str:
        """
        Generates a new random version token.

        Parameters:
        - None.

        Returns:
        - str: Version token.
        """
        return token_hex(self._VERSION_TOKEN_BYTES)

    def _decode_cached(
        self,
        key: str,
        value: Optional[bytes],
        dto_type: Type[DtoType]
    ) -> Optional[DtoType]:
        """
        Converts a cached JSON value to a DTO; a value that no longer matches the DTO is treated as a miss.

        Parameters:
        - key: Cache key of the value.
        - value: Cached JSON value.
        - dto_type: DTO class.

        Returns:
        - Optional[DtoType]: DTO, or None if there is no usable value.
        """
        if not value:
            return None

        try:
            return dto_type.model_validate_json(value)
        except Exception:
            self.logger.exception(f"Error while decoding cached value of {key}:")
            return None

    async def _write(
        self,
        entry: CacheEntry[DtoType],
        value: DtoType,
        expire: int,
        tags: Iterable[str]
    ) -> None:
        """
        Caches a value if the resource version is still the one of the entry, and registers it in tags.

        Parameters:
        - entry: Entry the value was loaded after.
        - value: Loaded DTO.
        - expire: Expiration time in seconds.
        - tags: Tag keys to register the key in.

        Returns:
        - None.
        """
        if entry.key is None or entry.version is None:
            return

        try:
            await self._write_item_script(
                keys=[entry.key, entry.version_key, *tags],
                args=[value.model_dump_json(), expire, entry.version]
            )
        except Exception:
            self.logger.exception(f"Error while caching {entry.key} in Redis:")

    def format_key(
        self,
        template: str,
        **values: Any
    ) -> str:
        """
        Builds a cache key from a template of `CacheConstants`.

        Parameters:
        - template: Key template.
        - **values: Values of every placeholder of the template.

        Returns:
        - str: Cache key.

        Raises:
        - KeyError: If a placeholder has no value.
        """
        return template.format(**values)

    async def get_item(
        self,
        key: str,
        version_key: str,
        dto_type: Type[DtoType]
    ) -> CacheEntry[DtoType]:
        """
        Reads a cached item together with the current resource version (created if missing).

        Parameters:
        - key: Item key.
        - version_key: Version key of the resource the item belongs to.
        - dto_type: DTO class of the item.

        Returns:
        - CacheEntry[DtoType]: Entry with the cached item in `value`, or None on a miss.
        """
        try:
            value, version = await self._read_item_script(
                keys=[key, version_key],
                args=[self._new_version()]
            )
        except Exception:
            self.logger.exception(f"Error while reading {key} from Redis:")
            # Without a version nothing is cached for this entry, the value could be outdated.
            return CacheEntry(key=key, version_key=version_key, version=None, value=None)

        return CacheEntry(
            key=key,
            version_key=version_key,
            version=version.decode(),
            value=self._decode_cached(
                key=key,
                value=value,
                dto_type=dto_type
            )
        )

    async def set_item(
        self,
        entry: CacheEntry[DtoType],
        value: DtoType,
        expire: int,
        tags: Optional[Iterable[str]] = None
    ) -> None:
        """
        Caches a loaded item if the resource version did not change since :meth:`get_item`, and registers it in tags.

        Parameters:
        - entry: Entry returned by :meth:`get_item`.
        - value: Loaded item.
        - expire: Expiration time in seconds.
        - tags: Tag keys the item is registered in.

        Returns:
        - None.
        """
        await self._write(
            entry=entry,
            value=value,
            expire=expire,
            tags=tags or []
        )

    async def get_page(
        self,
        key_template: str,
        key_values: Dict[str, Any],
        version_key: str,
        dto_type: Type[DtoType]
    ) -> CacheEntry[DtoType]:
        """
        Reads a cached page under the current resource version (created if missing).

        Parameters:
        - key_template: Page key template with a `{version}` placeholder.
        - key_values: Values of the other placeholders.
        - version_key: Version key of the resource.
        - dto_type: DTO class of the page.

        Returns:
        - CacheEntry[DtoType]: Entry with the cached page in `value`, or None on a miss.
        """
        # Split before the values are inserted: a search text may contain the placeholder itself.
        prefix_template, _, suffix_template = key_template.partition(self._VERSION_PLACEHOLDER)

        prefix = self.format_key(
            template=prefix_template,
            **key_values
        )

        suffix = self.format_key(
            template=suffix_template,
            **key_values
        )

        try:
            value, raw_version = await self._read_page_script(
                keys=[version_key],
                args=[self._new_version(), prefix, suffix]
            )
        except Exception:
            self.logger.exception(f"Error while reading a page of {version_key} from Redis:")
            # Without a version nothing is cached for this entry, the value could be outdated.
            return CacheEntry(key=None, version_key=version_key, version=None, value=None)

        version = raw_version.decode()
        key = f"{prefix}{version}{suffix}"

        return CacheEntry(
            key=key,
            version_key=version_key,
            version=version,
            value=self._decode_cached(
                key=key,
                value=value,
                dto_type=dto_type
            )
        )

    async def set_page(
        self,
        entry: CacheEntry[DtoType],
        value: DtoType,
        expire: int
    ) -> None:
        """
        Caches a loaded page if the resource version did not change since :meth:`get_page`.

        Parameters:
        - entry: Entry returned by :meth:`get_page`.
        - value: Loaded page.
        - expire: Expiration time in seconds.

        Returns:
        - None.
        """
        await self._write(
            entry=entry,
            value=value,
            expire=expire,
            tags=[]
        )

    async def invalidate(
        self,
        keys: Optional[Iterable[str]] = None,
        tags: Optional[Iterable[str]] = None,
        version_keys: Optional[Iterable[str]] = None,
        raise_on_error: bool = False
    ) -> None:
        """
        Atomically deletes items, deletes every item registered in the tags and replaces resource versions.

        Parameters:
        - keys: Item keys to delete.
        - tags: Tag keys whose items are deleted.
        - version_keys: Version keys to replace.
        - raise_on_error: If True, raises :class:`UnexpectedError` instead of logging it.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        keys = list(keys or [])
        tags = list(tags or [])
        version_keys = list(version_keys or [])

        if not keys and not tags and not version_keys:
            return

        try:
            await self._invalidate_script(
                keys=[*keys, *tags, *version_keys],
                args=[len(keys), len(tags), *(self._new_version() for _ in version_keys)]
            )
        except Exception as error:
            if raise_on_error:
                raise UnexpectedError("Error while invalidating cache") from error

            self.logger.exception(
                f"Error while invalidating keys={keys}, tags={tags}, version_keys={version_keys} in Redis:"
            )

    async def get(
        self,
        key: str,
        expire: Optional[int] = None,
        raise_on_error: bool = False
    ) -> Optional[Any]:
        """
        Gets a plain cached value from Redis by its exact key.

        Parameters:
        - key: The Redis key to get.
        - expire: New expiration time in seconds, set in the same request. None keeps the current one.
        - raise_on_error: If True, raises :class:`UnexpectedError` instead of returning None on Redis errors.

        Returns:
        - Any: The cached value, or None if not found or on error (when raise_on_error=False).

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        try:
            if expire is None:
                cached = await self._redis_client.get(key)
            else:
                cached = await self._redis_client.getex(
                    name=key,
                    ex=expire
                )

            return cached if cached else None
        except Exception as error:
            if raise_on_error:
                raise UnexpectedError("Error while getting value from cache") from error

            self.logger.exception(f"Error while getting key={key} from Redis:")
            return None

    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
        raise_on_error: bool = False
    ) -> bool:
        """
        Sets a plain value to Redis.

        Parameters:
        - key: The key of the value.
        - value: The value to store.
        - expire: The expiration time in seconds.
        - raise_on_error: If True, raises :class:`UnexpectedError` instead of returning False on Redis errors.

        Returns:
        - bool: True if the value was successfully set, False on error (when raise_on_error=False).

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        try:
            await self._redis_client.set(
                name=key,
                value=value,
                ex=expire
            )
            return True
        except Exception as error:
            if raise_on_error:
                raise UnexpectedError("Error while writing value to cache") from error

            self.logger.exception(f"Error while setting {key} in Redis:")
            return False

    async def delete(
        self,
        keys: Union[str, Iterable[str]],
        raise_on_error: bool = False
    ) -> None:
        """
        Deletes plain values from Redis by their exact keys.

        Parameters:
        - keys: A single key or an iterable of keys.
        - raise_on_error: If True, raises :class:`UnexpectedError` instead of returning None on Redis errors.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        keys = [keys] if isinstance(keys, str) else list(keys)

        if not keys:
            return

        try:
            await self._redis_client.delete(*keys)
        except Exception as error:
            if raise_on_error:
                raise UnexpectedError("Error while deleting values from cache") from error

            self.logger.exception(f"Error while deleting keys={keys} from Redis:")

    async def clear(
        self,
        kept_prefixes: Iterable[str] = (),
        raise_on_error: bool = False
    ) -> None:
        """
        Clears all values from Redis except the ones to keep. The only operation that scans the keyspace.

        Parameters:
        - kept_prefixes: Prefixes of the keys that are not deleted.
        - raise_on_error: If True, raises :class:`UnexpectedError` instead of returning None on Redis errors.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        try:
            await self._clear_script(
                args=list(kept_prefixes)
            )
        except Exception as error:
            if raise_on_error:
                raise UnexpectedError("Error while clearing cache") from error

            self.logger.exception("Error while clearing Redis cache:")