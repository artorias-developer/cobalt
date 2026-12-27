#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.exceptions import NotFoundError
from domain.repositories import AbstractLoadersRepository
from application.contracts.clients import AbstractCacheClient
from application.contracts.services import AbstractLoadersService
from application.contracts.mappers import AbstractLoadersServiceMapper
from application.clients.caches.shared import CacheConstants
from application.dtos import (
    LoaderDto,
    LoaderCreateDto,
    LoaderUpdateDto
)


class LoadersService(AbstractLoadersService):
    """
    Loaders with a cache in front of the database, see :class:`AbstractLoadersService`.
    """
    cache_client: AbstractCacheClient
    loaders_repository: AbstractLoadersRepository
    loaders_mapper: AbstractLoadersServiceMapper

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        loaders_repository: AbstractLoadersRepository,
        loaders_mapper: AbstractLoadersServiceMapper
    ):
        self.cache_client = cache_client
        self.loaders_repository = loaders_repository
        self.loaders_mapper = loaders_mapper

    def _get_loader_tags(
        self,
        loader: LoaderDto
    ) -> List[str]:
        """
        Returns the cache tags of a loader (all keys of the loader).

        Parameters:
        - loader: :class:`LoaderDto`.

        Returns:
        - List[str]: Tag keys.
        """
        return [
            self.cache_client.format_key(
                template=CacheConstants.LOADERS_LOADER_TAG_KEY,
                loader_id=loader.id
            )
        ]

    async def _invalidate_loader(
        self,
        game_id: int,
        loader_id: int
    ) -> None:
        """
        Drops the cached loader, the cached game that embeds its loaders (with all games pages) and the cached servers
        of that game (with all servers pages).

        Parameters:
        - game_id: ID of the game.
        - loader_id: ID of the loader.

        Returns:
        - None.
        """
        await self.cache_client.invalidate(
            tags=[
                self.cache_client.format_key(
                    template=CacheConstants.LOADERS_LOADER_TAG_KEY,
                    loader_id=loader_id
                ),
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
                CacheConstants.LOADERS_VERSION_KEY,
                CacheConstants.GAMES_VERSION_KEY,
                CacheConstants.SERVERS_VERSION_KEY
            ]
        )

    async def get_one_by_id(
        self,
        game_id: int,
        loader_id: int
    ) -> LoaderDto:
        """
        Gets a loader by the ID.

        Parameters:
        - game_id: ID of the game.
        - loader_id: ID of the loader.

        Returns:
        - LoaderDto: :class:`LoaderDto` that was found.

        Raises:
        - NotFoundError: If the loader does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.LOADERS_ITEM_BY_ID_KEY,
                game_id=game_id,
                loader_id=loader_id
            ),
            version_key=CacheConstants.LOADERS_VERSION_KEY,
            dto_type=LoaderDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.loaders_repository.get_one_by_id(
            loader_id=loader_id,
            game_id=game_id
        )

        if not received_entity:
            raise NotFoundError(
                'Loader {loader_id} for game {game_id} not found',
                loader_id=loader_id,
                game_id=game_id
            )

        mapped_dto = self.loaders_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_loader_tags(
                loader=mapped_dto
            )
        )

        return mapped_dto

    async def get_one_by_name(
        self,
        game_id: int,
        name: str
    ) -> LoaderDto:
        """
        Gets a loader by the name.

        Parameters:
        - game_id: ID of the game.
        - name: Loader name.

        Returns:
        - LoaderDto: :class:`LoaderDto` that was found.

        Raises:
        - NotFoundError: If the loader does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.LOADERS_ITEM_BY_NAME_KEY,
                game_id=game_id,
                name=name
            ),
            version_key=CacheConstants.LOADERS_VERSION_KEY,
            dto_type=LoaderDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.loaders_repository.get_one_by_name(
            name=name,
            game_id=game_id
        )

        if not received_entity:
            raise NotFoundError(
                'Loader "{name}" for game {game_id} not found',
                name=name,
                game_id=game_id
            )

        mapped_dto = self.loaders_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_loader_tags(
                loader=mapped_dto
            )
        )

        return mapped_dto

    async def create_one(
        self,
        game_id: int,
        dto: LoaderCreateDto
    ) -> LoaderDto:
        """
        Creates a loader.

        Parameters:
        - game_id: ID of the game.
        - dto: :class:`LoaderCreateDto` with the values of the new loader.

        Returns:
        - LoaderDto: :class:`LoaderDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        mapped_entity = self.loaders_mapper.create_dto_to_entity(
            dto=dto
        )

        created_entity = await self.loaders_repository.create_one(
            game_id=game_id,
            entity=mapped_entity
        )

        await self.cache_client.invalidate(
            tags=[
                self.cache_client.format_key(
                    template=CacheConstants.GAMES_GAME_TAG_KEY,
                    game_id=created_entity.game_id
                ),
                self.cache_client.format_key(
                    template=CacheConstants.SERVERS_GAME_TAG_KEY,
                    game_id=created_entity.game_id
                )
            ],
            version_keys=[
                CacheConstants.GAMES_VERSION_KEY,
                CacheConstants.SERVERS_VERSION_KEY
            ]
        )

        return self.loaders_mapper.entity_to_dto(
            entity=created_entity
        )

    async def update_one(
        self,
        game_id: int,
        dto: LoaderUpdateDto
    ) -> LoaderDto:
        """
        Changes a loader.

        Parameters:
        - game_id: ID of the game.
        - dto: :class:`LoaderUpdateDto` with the changed values.

        Returns:
        - LoaderDto: :class:`LoaderDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the loader does not exist.
        """
        mapped_entity = self.loaders_mapper.update_dto_to_entity(
            dto=dto
        )

        updated_entity = await self.loaders_repository.update_one(
            game_id=game_id,
            entity=mapped_entity
        )

        if not updated_entity:
            raise NotFoundError("Loader {loader_id} not found", loader_id=mapped_entity.id)

        await self._invalidate_loader(
            game_id=updated_entity.game_id,
            loader_id=updated_entity.id
        )

        return self.loaders_mapper.entity_to_dto(
            entity=updated_entity
        )

    async def delete_one(
        self,
        game_id: int,
        loader_id: int
    ) -> None:
        """
        Deletes a loader.

        Parameters:
        - game_id: ID of the game.
        - loader_id: ID of the loader.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the loader does not exist.
        """
        deleted_entity = await self.loaders_repository.delete_one(
            game_id=game_id,
            loader_id=loader_id
        )

        if not deleted_entity:
            raise NotFoundError("Loader {loader_id} not found", loader_id=loader_id)

        await self._invalidate_loader(
            game_id=deleted_entity.game_id,
            loader_id=loader_id
        )