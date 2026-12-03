#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Caching of the attributes service: pages are versioned per server, writes also drop the server that embeds them.
"""

from unittest.mock import MagicMock, create_autospec

import pytest

from domain.exceptions import NotFoundError
from domain.entities import AttributeEntity, AttributesPageEntity
from domain.repositories import AbstractAttributesRepository
from domain.value_objects import AttributeKey
from application.mappers import AttributesServiceMapper
from application.services import AttributesService
from application.clients.caches.shared import CacheConstants
from application.dtos import AttributesGetPageDto, AttributeCreateDto, AttributeUpdateDto

from helpers.factories import NOW, make_attribute_dto


def make_attribute_entity(attribute_id: int = 1, server_id: int = 3) -> AttributeEntity:
    return AttributeEntity(
        id=attribute_id,
        server_id=server_id,
        key=AttributeKey("max_players"),
        value="10",
        created_at=NOW,
        updated_at=NOW
    )


@pytest.fixture
def attributes_repository() -> MagicMock:
    return create_autospec(AbstractAttributesRepository, instance=True)


@pytest.fixture
def service(cache_client, attributes_repository) -> AttributesService:
    return AttributesService(
        cache_client=cache_client,
        attributes_repository=attributes_repository,
        attributes_mapper=AttributesServiceMapper()
    )


class TestReads:
    async def test_page_uses_server_version(self, service, cache_client, attributes_repository):
        attributes_repository.get_page.return_value = AttributesPageEntity(
            attributes=[make_attribute_entity()], total=1, page=1, pages=1
        )

        await service.get_page(3, AttributesGetPageDto(page=1))

        arguments = cache_client.get_page.await_args.kwargs
        assert arguments["key_template"] == CacheConstants.ATTRIBUTES_PAGE_KEY
        assert arguments["key_values"]["server_id"] == 3
        assert arguments["version_key"] == "attributes:version:3"

    async def test_item_returns_cached_attribute(self, service, cache_values, attributes_repository):
        cache_values["attributes:item:id:3:1"] = make_attribute_dto(attribute_id=1, server_id=3).model_dump_json()

        result = await service.get_one_by_id(server_id=3, attribute_id=1)

        assert result.id == 1
        attributes_repository.get_one_by_id.assert_not_awaited()

    async def test_item_is_tagged_with_its_server(self, service, cache_client, attributes_repository):
        attributes_repository.get_one_by_id.return_value = make_attribute_entity()

        result = await service.get_one_by_id(server_id=3, attribute_id=1)

        arguments = cache_client.get_item.await_args.kwargs
        assert arguments["key"] == "attributes:item:id:3:1"
        assert arguments["version_key"] == "attributes:version:3"
        set_arguments = cache_client.set_item.await_args.kwargs
        assert set_arguments["tags"] == ["attributes:tag:server:3"]

    async def test_missing_attribute_raises(self, service, attributes_repository):
        attributes_repository.get_one_by_id.return_value = None

        with pytest.raises(NotFoundError):
            await service.get_one_by_id(server_id=3, attribute_id=1)


class TestWrites:
    async def test_create_drops_pages_and_server(self, service, cache_client, attributes_repository):
        attributes_repository.create_one.return_value = make_attribute_entity()

        await service.create_one(3, AttributeCreateDto(key="max_players", value="10"))

        cache_client.invalidate.assert_awaited_once_with(
            keys=["servers:item:id:3"],
            version_keys=["attributes:version:3", "servers:version"]
        )

    async def test_update_drops_attribute_pages_and_server(self, service, cache_client, attributes_repository):
        attributes_repository.update_one.return_value = make_attribute_entity(attribute_id=1)

        await service.update_one(3, AttributeUpdateDto(id=1, value="20"))

        cache_client.invalidate.assert_awaited_once_with(
            keys=["servers:item:id:3", "attributes:item:id:3:1"],
            version_keys=["attributes:version:3", "servers:version"]
        )

    async def test_delete_many_drops_every_attribute(self, service, cache_client, attributes_repository):
        attributes_repository.delete_many.return_value = [
            make_attribute_entity(attribute_id=1),
            make_attribute_entity(attribute_id=2)
        ]

        await service.delete_many(3, [1, 2])

        cache_client.invalidate.assert_awaited_once_with(
            keys=["servers:item:id:3", "attributes:item:id:3:1", "attributes:item:id:3:2"],
            version_keys=["attributes:version:3", "servers:version"]
        )

    async def test_missing_attribute_keeps_cache(self, service, cache_client, attributes_repository):
        attributes_repository.delete_one.return_value = None

        with pytest.raises(NotFoundError):
            await service.delete_one(server_id=3, attribute_id=1)

        cache_client.invalidate.assert_not_awaited()
