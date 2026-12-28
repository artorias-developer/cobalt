#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from secrets import token_urlsafe
from typing import ClassVar, List, Tuple

from domain.exceptions import (
    NotFoundError,
    AuthenticationError
)
from domain.value_objects import Password, Batch
from domain.repositories import AbstractUsersRepository
from application.contracts.clients import AbstractCacheClient
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.services import (
    AbstractUsersService,
    AbstractRolesService
)
from application.contracts.hashers import AbstractHasher
from application.contracts.mappers import AbstractUsersServiceMapper
from application.clients.caches.shared import CacheConstants
from application.managers.events.shared import RoleEventEnum
from application.shared import gather_in_batches
from application.dtos import (
    UserDto,
    UserCredentialsDto,
    UsersGetPageDto,
    UsersPageDto,
    UserCreateDto,
    UserUpdateDto
)


class UsersService(AbstractUsersService):
    """
    Users with a cache in front of the database, see :class:`AbstractUsersService`.
    """
    _SESSIONS_VERSION_BYTES: ClassVar[int] = 16

    cache_client: AbstractCacheClient
    users_repository: AbstractUsersRepository
    users_mapper: AbstractUsersServiceMapper
    hasher: AbstractHasher
    roles_service: AbstractRolesService
    connections_manager: AbstractConnectionsManager

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        users_repository: AbstractUsersRepository,
        users_mapper: AbstractUsersServiceMapper,
        hasher: AbstractHasher,
        roles_service: AbstractRolesService,
        connections_manager: AbstractConnectionsManager
    ):
        self.cache_client = cache_client
        self.users_repository = users_repository
        self.users_mapper = users_mapper
        self.hasher = hasher
        self.roles_service = roles_service
        self.connections_manager = connections_manager

    def _generate_sessions_version(self) -> str:
        """
        Generates a new random version of a user's sessions; a session is valid only while it carries the current
        version, so replacing it ends every session of the user.

        Parameters:
        - None.

        Returns:
        - str: Sessions version.
        """
        return token_urlsafe(self._SESSIONS_VERSION_BYTES)

    async def _hash_password(
        self,
        password: str
    ) -> Tuple[str, str]:
        """
        Generates a salt and hashes the given password.

        Parameters:
        - password: Password to hash.

        Returns:
        - Tuple: Hashed password and local salt.
        """
        salt = self.hasher.generate_salt(
            length=32
        )

        hashed_password = await self.hasher.hash(
            plain=password,
            salt=salt
        )

        return hashed_password, salt

    def _get_user_tags(
        self,
        user: UserDto
    ) -> List[str]:
        """
        Returns the cache tags of a user: its own (all keys of the user) and its role's.

        Parameters:
        - user: :class:`UserDto`.

        Returns:
        - List[str]: Tag keys.
        """
        return [
            self.cache_client.format_key(
                template=CacheConstants.USERS_USER_TAG_KEY,
                user_id=user.id
            ),
            self.cache_client.format_key(
                template=CacheConstants.USERS_ROLE_TAG_KEY,
                role_id=user.role.id
            )
        ]

    async def _invalidate_users(
        self,
        user_ids: List[int]
    ) -> None:
        """
        Drops the cached items of the given users and all cached users pages.

        Parameters:
        - user_ids: IDs of the users.

        Returns:
        - None.
        """
        await self.cache_client.invalidate(
            tags=[
                self.cache_client.format_key(
                    template=CacheConstants.USERS_USER_TAG_KEY,
                    user_id=user_id
                )
                for user_id in user_ids
            ],
            version_keys=[
                CacheConstants.USERS_VERSION_KEY
            ]
        )

    async def get_page(
        self,
        dto: UsersGetPageDto
    ) -> UsersPageDto:
        """
        Gets one page of users, from the cache if it is there.

        Parameters:
        - dto: :class:`UsersGetPageDto` with the page, search and sorting.

        Returns:
        - UsersPageDto: :class:`UsersPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        cache_entry = await self.cache_client.get_page(
            key_template=CacheConstants.USERS_PAGE_KEY,
            key_values={
                "page": dto.page,
                "search": dto.search,
                "sort_field": dto.sort_field,
                "sort_direction": dto.sort_direction,
                "limit": dto.limit
            },
            version_key=CacheConstants.USERS_VERSION_KEY,
            dto_type=UsersPageDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        mapped_entity = self.users_mapper.get_page_dto_to_entity(
            dto=dto
        )

        received_entity = await self.users_repository.get_page(
            entity=mapped_entity
        )

        if not received_entity.users:
            raise NotFoundError("Users not found")

        mapped_dto = self.users_mapper.page_entity_to_dto(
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
        user_id: int
    ) -> UserDto:
        """
        Gets a user by the ID.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - UserDto: :class:`UserDto` that was found.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.USERS_ITEM_BY_ID_KEY,
                user_id=user_id
            ),
            version_key=CacheConstants.USERS_VERSION_KEY,
            dto_type=UserDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.users_repository.get_one_by_id(
            user_id=user_id
        )

        if not received_entity:
            raise NotFoundError("User {user_id} not found", user_id=user_id)

        mapped_dto = self.users_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_user_tags(
                user=mapped_dto
            )
        )

        return mapped_dto

    async def get_one_by_login(
        self,
        login: str
    ) -> UserDto:
        """
        Gets a user by the login.

        Parameters:
        - login: User login.

        Returns:
        - UserDto: :class:`UserDto` that was found.

        Raises:
        - AuthenticationError: If the user does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.USERS_ITEM_BY_LOGIN_KEY,
                login=login
            ),
            version_key=CacheConstants.USERS_VERSION_KEY,
            dto_type=UserDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.users_repository.get_one_by_login(
            login=login
        )

        if not received_entity:
            raise AuthenticationError("Invalid login or password")

        mapped_dto = self.users_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_user_tags(
                user=mapped_dto
            )
        )

        return mapped_dto

    async def get_credentials_by_id(
        self,
        user_id: int
    ) -> UserCredentialsDto:
        """
        Gets the password hash and salt of a user by ID. Never cached.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - UserCredentialsDto: :class:`UserCredentialsDto` that was found.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        received_entity = await self.users_repository.get_one_by_id(
            user_id=user_id
        )

        if not received_entity:
            raise NotFoundError("User {user_id} not found", user_id=user_id)

        return self.users_mapper.entity_to_credentials_dto(
            entity=received_entity
        )

    async def get_credentials_by_login(
        self,
        login: str
    ) -> UserCredentialsDto:
        """
        Gets the password hash and salt of a user by login. Never cached.

        Parameters:
        - login: User login.

        Returns:
        - UserCredentialsDto: :class:`UserCredentialsDto` that was found.

        Raises:
        - AuthenticationError: If the user does not exist (the login's existence is not revealed).
        """
        received_entity = await self.users_repository.get_one_by_login(
            login=login
        )

        if not received_entity:
            raise AuthenticationError("Invalid login or password")

        return self.users_mapper.entity_to_credentials_dto(
            entity=received_entity
        )

    async def create_one(
        self,
        dto: UserCreateDto
    ) -> UserDto:
        """
        Creates a user.

        Parameters:
        - dto: :class:`UserCreateDto` with the values of the new user.

        Returns:
        - UserDto: :class:`UserDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        password = Password(dto.password)

        hashed_password, local_salt = await self._hash_password(
            password=password.value
        )

        mapped_entity = self.users_mapper.create_dto_to_entity(
            dto=dto,
            hashed_password=hashed_password,
            salt=local_salt,
            sessions_version=self._generate_sessions_version()
        )

        created_entity = await self.users_repository.create_one(
            entity=mapped_entity
        )

        await self.cache_client.invalidate(
            version_keys=[
                CacheConstants.USERS_VERSION_KEY
            ]
        )

        return self.users_mapper.entity_to_dto(
            entity=created_entity
        )

    async def update_one(
        self,
        user_id: int,
        dto: UserUpdateDto,
        with_reconnect: bool = True
    ) -> UserDto:
        """
        Updates an existing user.

        A new password ends every session of the user (the sessions version is replaced) and makes the user's WebSocket
        connections reconnect.

        Parameters:
        - user_id: ID of the user.
        - dto: :class:`UserUpdateDto` with the changed values.
        - with_reconnect: Reconnect the user after a password change; False if the caller does it.

        Returns:
        - UserDto: :class:`UserDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist, or if the user does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        if dto.password is not None:
            password = Password(dto.password)

            hashed_password, local_salt = await self._hash_password(
                password=password.value
            )

            sessions_version = self._generate_sessions_version()
        else:
            hashed_password = None
            local_salt = None
            sessions_version = None

        mapped_entity = self.users_mapper.update_dto_to_entity(
            user_id=user_id,
            dto=dto,
            hashed_password=hashed_password,
            salt=local_salt,
            sessions_version=sessions_version
        )

        updated_entity = await self.users_repository.update_one(
            entity=mapped_entity
        )

        if not updated_entity:
            raise NotFoundError("User {user_id} not found", user_id=user_id)

        await self._invalidate_users(
            user_ids=[user_id]
        )

        mapped_dto = self.users_mapper.entity_to_dto(
            entity=updated_entity
        )

        if dto.role_id is not None:
            connections = await self.connections_manager.get_connections()
            data_dict = mapped_dto.role.model_dump(mode="json")

            connection_ids = [
                connection_id
                for connection_id, connection in connections.items()
                if connection.state.user.id == user_id and connection.state.user.role.id != mapped_dto.role.id
            ]

            await gather_in_batches(
                awaitables=[
                    self.connections_manager.send_to_connection(
                        connection_id=connection_id,
                        data={
                            "type": "message",
                            "event": RoleEventEnum.USER_ROLE_UPDATE,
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

        if sessions_version is not None and with_reconnect:
            await self.connections_manager.reconnect_user(
                user_id=user_id
            )

        return mapped_dto

    async def delete_one(
        self,
        user_id: int
    ) -> None:
        """
        Deletes an existing user and closes their WebSocket connections: they are told to reconnect and the session
        check rejects them.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        deleted_entity = await self.users_repository.delete_one(
            user_id=user_id
        )

        if not deleted_entity:
            raise NotFoundError("User {user_id} not found", user_id=user_id)

        await self._invalidate_users(
            user_ids=[user_id]
        )

        await self.connections_manager.reconnect_user(
            user_id=user_id
        )

    async def delete_many(
        self,
        user_ids: List[int]
    ) -> None:
        """
        Deletes multiple existing users and closes their WebSocket connections.

        Parameters:
        - user_ids: IDs of the users.

        Returns:
        - None.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If none of the users exists.
        """
        deleted_entities = await self.users_repository.delete_many(
            user_ids=Batch(user_ids)
        )

        if not deleted_entities:
            raise NotFoundError("Users not found")

        await self._invalidate_users(
            user_ids=[entity.id for entity in deleted_entities]
        )

        for entity in deleted_entities:
            await self.connections_manager.reconnect_user(
                user_id=entity.id
            )
