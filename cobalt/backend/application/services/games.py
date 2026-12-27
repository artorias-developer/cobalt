#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.exceptions import NotFoundError
from domain.repositories import AbstractGamesRepository
from application.contracts.clients import AbstractCacheClient
from application.contracts.services import AbstractGamesService
from application.contracts.mappers import AbstractGamesServiceMapper
from application.clients.caches.shared import CacheConstants
from application.dtos import (
    GameDto,
    GamesGetPageDto,
    GamesPageDto,
    GameCreateDto,
    GameUpdateDto
)


class GamesService(AbstractGamesService):
    """
    Games with a cache in front of the database, see :class:`AbstractGamesService`.
    """
    cache_client: AbstractCacheClient
    games_repository: AbstractGamesRepository
    games_mapper: AbstractGamesServiceMapper

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        games_repository: AbstractGamesRepository,
        games_mapper: AbstractGamesServiceMapper
    ):
        self.cache_client = cache_client
        self.games_repository = games_repository
        self.games_mapper = games_mapper

    def _get_game_tags(
        self,
        game: GameDto
    ) -> List[str]:
        """
        Returns the cache tags of a game (all keys of the game).

        Parameters:
        - game: :class:`GameDto`.

        Returns:
        - List[str]: Tag keys.
        """
        return [
            self.cache_client.format_key(
                template=CacheConstants.GAMES_GAME_TAG_KEY,
                game_id=game.id
            )
        ]

    async def _invalidate_game(
        self,
        game_id: int
    ) -> None:
        """
        Drops the cached game, all games pages and the cached servers of the game (with all servers pages).

        Parameters:
        - game_id: ID of the game.

        Returns:
        - None.
        """
        await self.cache_client.invalidate(
            tags=[
                self.cache_client.format_key(
                    template=CacheConstants.GAMES_GAME_TAG_KEY,
                    game_id=game_id
                ),
                self.cache_client.format_key(
                    template=CacheConstants.SERVERS_GAME_TAG_KEY,
                    game_id=game_id
                )
            ],
            version_keys=[
                CacheConstants.GAMES_VERSION_KEY,
                CacheConstants.SERVERS_VERSION_KEY
            ]
        )

    async def get_page(
        self,
        dto: GamesGetPageDto
    ) -> GamesPageDto:
        """
        Gets one page of games, from the cache if it is there.

        Parameters:
        - dto: :class:`GamesGetPageDto` with the page, search and sorting.

        Returns:
        - GamesPageDto: :class:`GamesPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        cache_entry = await self.cache_client.get_page(
            key_template=CacheConstants.GAMES_PAGE_KEY,
            key_values={
                "page": dto.page,
                "search": dto.search,
                "sort_field": dto.sort_field,
                "sort_direction": dto.sort_direction,
                "limit": dto.limit
            },
            version_key=CacheConstants.GAMES_VERSION_KEY,
            dto_type=GamesPageDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        mapped_entity = self.games_mapper.get_page_dto_to_entity(
            dto=dto
        )

        received_entity = await self.games_repository.get_page(
            entity=mapped_entity
        )

        if not received_entity.games:
            raise NotFoundError("Game not found")

        mapped_dto = self.games_mapper.page_entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_page(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR
        )

        return mapped_dto

    async def get_one_by_id(
        self,
        game_id: int
    ) -> GameDto:
        """
        Gets a game by the ID.

        Parameters:
        - game_id: ID of the game.

        Returns:
        - GameDto: :class:`GameDto` that was found.

        Raises:
        - NotFoundError: If the game does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.GAMES_ITEM_BY_ID_KEY,
                game_id=game_id
            ),
            version_key=CacheConstants.GAMES_VERSION_KEY,
            dto_type=GameDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.games_repository.get_one_by_id(
            game_id=game_id
        )

        if not received_entity:
            raise NotFoundError("Game {game_id} not found", game_id=game_id)

        mapped_dto = self.games_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_game_tags(
                game=mapped_dto
            )
        )

        return mapped_dto

    async def get_one_by_name(
        self,
        name: str
    ) -> GameDto:
        """
        Gets a game by the name.

        Parameters:
        - name: Game name.

        Returns:
        - GameDto: :class:`GameDto` that was found.

        Raises:
        - NotFoundError: If the game does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.GAMES_ITEM_BY_NAME_KEY,
                name=name
            ),
            version_key=CacheConstants.GAMES_VERSION_KEY,
            dto_type=GameDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.games_repository.get_one_by_name(
            name=name
        )

        if not received_entity:
            raise NotFoundError('Game "{name}" not found', name=name)

        mapped_dto = self.games_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_game_tags(
                game=mapped_dto
            )
        )

        return mapped_dto

    async def create_one(
        self,
        dto: GameCreateDto
    ) -> GameDto:
        """
        Adds a game.

        Parameters:
        - dto: :class:`GameCreateDto` with the values of the new game.

        Returns:
        - GameDto: :class:`GameDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        mapped_entity = self.games_mapper.create_dto_to_entity(
            dto=dto
        )

        created_entity = await self.games_repository.create_one(
            entity=mapped_entity
        )

        await self.cache_client.invalidate(
            version_keys=[
                CacheConstants.GAMES_VERSION_KEY
            ]
        )

        return self.games_mapper.entity_to_dto(
            entity=created_entity
        )

    async def update_one(
        self,
        game_id: int,
        dto: GameUpdateDto
    ) -> GameDto:
        """
        Changes a game.

        Parameters:
        - game_id: ID of the game.
        - dto: :class:`GameUpdateDto` with the changed values.

        Returns:
        - GameDto: :class:`GameDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the game does not exist.
        """
        mapped_entity = self.games_mapper.update_dto_to_entity(
            game_id=game_id,
            dto=dto
        )

        updated_entity = await self.games_repository.update_one(
            entity=mapped_entity
        )

        if not updated_entity:
            raise NotFoundError("Game {game_id} not found", game_id=game_id)

        await self._invalidate_game(
            game_id=game_id
        )

        return self.games_mapper.entity_to_dto(
            entity=updated_entity
        )

    async def delete_one(
        self,
        game_id: int
    ) -> None:
        """
        Deletes a game.

        Parameters:
        - game_id: ID of the game.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the game does not exist.
        """
        deleted_entity = await self.games_repository.delete_one(
            game_id=game_id
        )

        if not deleted_entity:
            raise NotFoundError("Game {game_id} not found", game_id=game_id)

        await self._invalidate_game(
            game_id=game_id
        )