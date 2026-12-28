#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.exceptions import NotFoundError
from domain.value_objects import Batch
from domain.repositories import AbstractRolesRepository
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.clients import AbstractCacheClient
from application.contracts.services import AbstractRolesService
from application.contracts.mappers import AbstractRolesServiceMapper
from application.clients.caches.shared import CacheConstants
from application.managers.events.shared import RoleEventEnum
from application.shared import gather_in_batches
from application.dtos import (
    RoleDto,
    RolesGetPageDto,
    RolesPageDto,
    RoleCreateDto,
    RoleUpdateDto
)


class RolesService(AbstractRolesService):
    """
    Roles with a cache in front of the database, see :class:`AbstractRolesService`.
    """
    cache_client: AbstractCacheClient
    roles_repository: AbstractRolesRepository
    roles_mapper: AbstractRolesServiceMapper
    connections_manager: AbstractConnectionsManager

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        roles_repository: AbstractRolesRepository,
        roles_mapper: AbstractRolesServiceMapper,
        connections_manager: AbstractConnectionsManager
    ):
        self.cache_client = cache_client
        self.roles_repository = roles_repository
        self.roles_mapper = roles_mapper
        self.connections_manager = connections_manager

    async def _invalidate_roles(
        self,
        role_ids: List[int]
    ) -> None:
        """
        Drops the cached roles, all roles pages and the cached users that embed these roles (with all users pages).

        Parameters:
        - role_ids: IDs of the roles.

        Returns:
        - None.
        """
        await self.cache_client.invalidate(
            keys=[
                self.cache_client.format_key(
                    template=CacheConstants.ROLES_ITEM_BY_ID_KEY,
                    role_id=role_id
                )
                for role_id in role_ids
            ],
            tags=[
                self.cache_client.format_key(
                    template=CacheConstants.USERS_ROLE_TAG_KEY,
                    role_id=role_id
                )
                for role_id in role_ids
            ],
            version_keys=[
                CacheConstants.ROLES_VERSION_KEY,
                CacheConstants.USERS_VERSION_KEY
            ]
        )

    async def get_page(
        self,
        dto: RolesGetPageDto
    ) -> RolesPageDto:
        """
        Gets one page of roles, from the cache if it is there.

        Parameters:
        - dto: :class:`RolesGetPageDto` with the page, search and sorting.

        Returns:
        - RolesPageDto: :class:`RolesPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        cache_entry = await self.cache_client.get_page(
            key_template=CacheConstants.ROLES_PAGE_KEY,
            key_values={
                "page": dto.page,
                "search": dto.search,
                "sort_field": dto.sort_field,
                "sort_direction": dto.sort_direction,
                "limit": dto.limit
            },
            version_key=CacheConstants.ROLES_VERSION_KEY,
            dto_type=RolesPageDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        mapped_entity = self.roles_mapper.get_page_dto_to_entity(
            dto=dto
        )

        received_entity = await self.roles_repository.get_page(
            entity=mapped_entity
        )

        if not received_entity.roles:
            raise NotFoundError("Roles not found")

        mapped_dto = self.roles_mapper.page_entity_to_dto(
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
        role_id: int
    ) -> RoleDto:
        """
        Gets a role by the ID.

        Parameters:
        - role_id: ID of the role.

        Returns:
        - RoleDto: :class:`RoleDto` that was found.

        Raises:
        - NotFoundError: If the role does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.ROLES_ITEM_BY_ID_KEY,
                role_id=role_id
            ),
            version_key=CacheConstants.ROLES_VERSION_KEY,
            dto_type=RoleDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.roles_repository.get_one_by_id(
            role_id=role_id
        )

        if not received_entity:
            raise NotFoundError("Role {role_id} not found", role_id=role_id)

        mapped_dto = self.roles_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR
        )

        return mapped_dto

    async def create_one(
        self,
        dto: RoleCreateDto
    ) -> RoleDto:
        """
        Creates a role.

        Parameters:
        - dto: :class:`RoleCreateDto` with the values of the new role.

        Returns:
        - RoleDto: :class:`RoleDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        mapped_entity = self.roles_mapper.create_dto_to_entity(
            dto=dto
        )

        created_entity = await self.roles_repository.create_one(
            entity=mapped_entity
        )

        await self.cache_client.invalidate(
            version_keys=[
                CacheConstants.ROLES_VERSION_KEY
            ]
        )

        return self.roles_mapper.entity_to_dto(
            entity=created_entity
        )

    async def update_one(
        self,
        role_id: int,
        dto: RoleUpdateDto
    ) -> RoleDto:
        """
        Changes a role.

        Parameters:
        - role_id: ID of the role.
        - dto: :class:`RoleUpdateDto` with the changed values.

        Returns:
        - RoleDto: :class:`RoleDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the role does not exist.
        """
        mapped_entity = self.roles_mapper.update_dto_to_entity(
            role_id=role_id,
            dto=dto
        )

        updated_entity = await self.roles_repository.update_one(
            entity=mapped_entity
        )

        if not updated_entity:
            raise NotFoundError("Role {role_id} not found", role_id=role_id)

        await self._invalidate_roles(
            role_ids=[role_id]
        )

        mapped_dto = self.roles_mapper.entity_to_dto(
            entity=updated_entity
        )

        connections = await self.connections_manager.get_connections()
        data_dict = mapped_dto.model_dump(mode="json")

        connection_ids = [
            connection_id
            for connection_id, connection in connections.items()
            if connection.state.user.role.id == role_id
        ]

        await gather_in_batches(
            awaitables=[
                self.connections_manager.send_to_connection(
                    connection_id=connection_id,
                    data={
                        "type": "message",
                        "event": RoleEventEnum.ROLE_UPDATE,
                        "data": data_dict
                    }
                )
                for connection_id in connection_ids
            ]
        )

        await gather_in_batches(
            awaitables=[
                self.connections_manager.reconnect(
                    connection_id=connection_id
                )
                for connection_id in connection_ids
            ]
        )

        return mapped_dto

    async def delete_one(
        self,
        role_id: int
    ) -> None:
        """
        Deletes a role.

        Parameters:
        - role_id: ID of the role.

        Returns:
        - None.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the role does not exist.
        """
        deleted_entity = await self.roles_repository.delete_one(
            role_id=role_id
        )

        if not deleted_entity:
            raise NotFoundError("Role {role_id} not found", role_id=role_id)

        await self._invalidate_roles(
            role_ids=[role_id]
        )

    async def delete_many(
        self,
        role_ids: List[int]
    ) -> None:
        """
        Deletes several roles with one statement. IDs that do not exist are skipped.

        Parameters:
        - role_ids: IDs of the roles.

        Returns:
        - None.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If none of the roles exists.
        """
        deleted_entities = await self.roles_repository.delete_many(
            role_ids=Batch(role_ids)
        )

        if not deleted_entities:
            raise NotFoundError("Roles not found")

        await self._invalidate_roles(
            role_ids=[entity.id for entity in deleted_entities]
        )