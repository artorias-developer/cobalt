#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Caching of the games service: items by ID and name share one tag, writes drop the game and its servers.
"""

from unittest.mock import MagicMock, create_autospec

import pytest

from domain.exceptions import NotFoundError
from domain.entities import GamesPageEntity
from domain.repositories import AbstractGamesRepository
from application.mappers import GamesServiceMapper, LoadersServiceMapper
from application.services import GamesService
from application.clients.caches.shared import CacheConstants
from application.dtos import GamesGetPageDto, GamesPageDto, GameUpdateDto, GameCreateDto

from helpers.factories import make_game_dto, make_game_entity


@pytest.fixture
def games_repository() -> MagicMock:
    return create_autospec(AbstractGamesRepository, instance=True)


@pytest.fixture
def service(cache_client, games_repository) -> GamesService:
    return GamesService(
        cache_client=cache_client,
        games_repository=games_repository,
        games_mapper=GamesServiceMapper(loaders_mapper=LoadersServiceMapper())
    )


class TestGetPage:
    async def test_returns_cached_page(self, service, cache_values, games_repository):
        cached = GamesPageDto(games=[make_game_dto()], total=1, page=1, pages=1)
        cache_values["games:page:current:1:None:id:desc:10"] = cached.model_dump_json()

        result = await service.get_page(GamesGetPageDto(page=1))

        assert result == cached
        games_repository.get_page.assert_not_awaited()

    async def test_loads_page_under_games_version(self, service, cache_client, games_repository):
        games_repository.get_page.return_value = GamesPageEntity(games=[make_game_entity()], total=1, page=1, pages=1)

        result = await service.get_page(GamesGetPageDto(page=1))

        assert result.games[0].name == "minecraft"
        arguments = cache_client.get_page.await_args.kwargs
        assert arguments["key_template"] == CacheConstants.GAMES_PAGE_KEY
        assert arguments["version_key"] == "games:version"

    async def test_empty_page_raises(self, service, games_repository):
        games_repository.get_page.return_value = GamesPageEntity(games=[], total=0, page=1, pages=0)

        with pytest.raises(NotFoundError):
            await service.get_page(GamesGetPageDto(page=1))


class TestGetOne:
    async def test_by_id_returns_cached_game(self, service, cache_values, games_repository):
        cache_values["games:item:id:4"] = make_game_dto(game_id=4).model_dump_json()

        result = await service.get_one_by_id(4)

        assert result.id == 4
        games_repository.get_one_by_id.assert_not_awaited()

    async def test_by_id_and_name_share_the_game_tag(self, service, cache_client, games_repository):
        games_repository.get_one_by_id.return_value = make_game_entity(game_id=4)
        games_repository.get_one_by_name.return_value = make_game_entity(game_id=4)

        await service.get_one_by_id(4)
        id_arguments = cache_client.get_item.await_args.kwargs
        id_tags = cache_client.set_item.await_args.kwargs["tags"]
        await service.get_one_by_name("minecraft")
        name_arguments = cache_client.get_item.await_args.kwargs
        name_tags = cache_client.set_item.await_args.kwargs["tags"]

        assert id_arguments["key"] == "games:item:id:4"
        assert name_arguments["key"] == "games:item:name:minecraft"
        assert id_tags == name_tags == ["games:tag:game:4"]

    async def test_missing_game_raises(self, service, games_repository):
        games_repository.get_one_by_id.return_value = None
        games_repository.get_one_by_name.return_value = None

        with pytest.raises(NotFoundError):
            await service.get_one_by_id(4)

        with pytest.raises(NotFoundError):
            await service.get_one_by_name("minecraft")


class TestWrites:
    async def test_create_drops_games_pages(self, service, cache_client, games_repository):
        games_repository.create_one.return_value = make_game_entity()

        await service.create_one(GameCreateDto(name="minecraft"))

        cache_client.invalidate.assert_awaited_once_with(version_keys=["games:version"])

    async def test_update_drops_game_and_its_servers(self, service, cache_client, games_repository):
        games_repository.update_one.return_value = make_game_entity(game_id=4)

        await service.update_one(4, GameUpdateDto(name="minecraft"))

        cache_client.invalidate.assert_awaited_once_with(
            tags=["games:tag:game:4", "servers:tag:game:4"],
            version_keys=["games:version", "servers:version"]
        )

    async def test_delete_drops_game_and_its_servers(self, service, cache_client, games_repository):
        games_repository.delete_one.return_value = make_game_entity(game_id=4)

        await service.delete_one(4)

        cache_client.invalidate.assert_awaited_once_with(
            tags=["games:tag:game:4", "servers:tag:game:4"],
            version_keys=["games:version", "servers:version"]
        )

    async def test_missing_game_keeps_cache(self, service, cache_client, games_repository):
        games_repository.update_one.return_value = None

        with pytest.raises(NotFoundError):
            await service.update_one(4, GameUpdateDto(name="minecraft"))

        cache_client.invalidate.assert_not_awaited()
