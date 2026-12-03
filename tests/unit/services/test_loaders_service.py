#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Caching of the loaders service: a loader change also drops the game that embeds it and the game's servers.
"""

from unittest.mock import MagicMock, create_autospec

import pytest

from domain.exceptions import NotFoundError
from domain.repositories import AbstractLoadersRepository
from application.mappers import LoadersServiceMapper
from application.services import LoadersService
from application.dtos import LoaderCreateDto, LoaderUpdateDto

from helpers.factories import make_loader_dto, make_loader_entity

LOADER_DROP_VERSION_KEYS = ["loaders:version", "games:version", "servers:version"]


@pytest.fixture
def loaders_repository() -> MagicMock:
    return create_autospec(AbstractLoadersRepository, instance=True)


@pytest.fixture
def service(cache_client, loaders_repository) -> LoadersService:
    return LoadersService(
        cache_client=cache_client,
        loaders_repository=loaders_repository,
        loaders_mapper=LoadersServiceMapper()
    )


class TestGetOne:
    async def test_by_id_returns_cached_loader(self, service, cache_values, loaders_repository):
        cache_values["loaders:item:id:1:2"] = make_loader_dto(loader_id=2).model_dump_json()

        result = await service.get_one_by_id(game_id=1, loader_id=2)

        assert result.id == 2
        loaders_repository.get_one_by_id.assert_not_awaited()

    async def test_by_id_and_name_share_the_loader_tag(self, service, cache_client, loaders_repository):
        loaders_repository.get_one_by_id.return_value = make_loader_entity(loader_id=2)
        loaders_repository.get_one_by_name.return_value = make_loader_entity(loader_id=2)

        await service.get_one_by_id(game_id=1, loader_id=2)
        id_arguments = cache_client.get_item.await_args.kwargs
        id_tags = cache_client.set_item.await_args.kwargs["tags"]
        await service.get_one_by_name(game_id=1, name="vanilla")
        name_arguments = cache_client.get_item.await_args.kwargs
        name_tags = cache_client.set_item.await_args.kwargs["tags"]

        assert id_arguments["key"] == "loaders:item:id:1:2"
        assert name_arguments["key"] == "loaders:item:name:1:vanilla"
        assert id_arguments["version_key"] == "loaders:version"
        assert id_tags == name_tags == ["loaders:tag:loader:2"]

    async def test_missing_loader_raises(self, service, loaders_repository):
        loaders_repository.get_one_by_id.return_value = None

        with pytest.raises(NotFoundError):
            await service.get_one_by_id(game_id=1, loader_id=2)


class TestWrites:
    async def test_create_drops_game_and_its_servers(self, service, cache_client, loaders_repository):
        loaders_repository.create_one.return_value = make_loader_entity(loader_id=2, game_id=1)

        await service.create_one(1, LoaderCreateDto(name="paper", versions=["1.0.0"]))

        cache_client.invalidate.assert_awaited_once_with(
            tags=["games:tag:game:1", "servers:tag:game:1"],
            version_keys=["games:version", "servers:version"]
        )

    async def test_update_drops_loader_game_and_servers(self, service, cache_client, loaders_repository):
        loaders_repository.update_one.return_value = make_loader_entity(loader_id=2, game_id=1)

        await service.update_one(1, LoaderUpdateDto(id=2, versions=["1.0.0"]))

        cache_client.invalidate.assert_awaited_once_with(
            tags=["loaders:tag:loader:2", "games:tag:game:1", "servers:tag:game:1"],
            version_keys=LOADER_DROP_VERSION_KEYS
        )

    async def test_delete_drops_loader_game_and_servers(self, service, cache_client, loaders_repository):
        loaders_repository.delete_one.return_value = make_loader_entity(loader_id=2, game_id=1)

        await service.delete_one(game_id=1, loader_id=2)

        cache_client.invalidate.assert_awaited_once_with(
            tags=["loaders:tag:loader:2", "games:tag:game:1", "servers:tag:game:1"],
            version_keys=LOADER_DROP_VERSION_KEYS
        )

    async def test_missing_loader_keeps_cache(self, service, cache_client, loaders_repository):
        loaders_repository.update_one.return_value = None

        with pytest.raises(NotFoundError):
            await service.update_one(1, LoaderUpdateDto(id=2, versions=["1.0.0"]))

        cache_client.invalidate.assert_not_awaited()
