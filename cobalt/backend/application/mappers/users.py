#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Optional, List

from domain.value_objects import (
    Login,
    HashedPassword,
    Salt,
    Search,
    PageNumber,
    PageLimit
)
from domain.entities import (
    UserEntity,
    UsersPageEntity,
    UsersGetPageEntity,
    UserCreateEntity,
    UserUpdateEntity
)
from application.contracts.mappers import (
    AbstractUsersServiceMapper,
    AbstractRolesServiceMapper,
    AbstractSettingsServiceMapper
)
from application.dtos import (
    UserDto,
    UserCredentialsDto,
    UsersPageDto,
    UsersGetPageDto,
    UserCreateDto,
    UserUpdateDto
)


class UsersServiceMapper(AbstractUsersServiceMapper):
    """
    Converts the users between entities and DTOs.
    """
    roles_mapper: AbstractRolesServiceMapper
    settings_mapper: AbstractSettingsServiceMapper

    def __init__(
        self,
        roles_mapper: AbstractRolesServiceMapper,
        settings_mapper: AbstractSettingsServiceMapper
    ):
        self.roles_mapper = roles_mapper
        self.settings_mapper = settings_mapper

    def entity_to_dto(
        self,
        entity: UserEntity
    ) -> UserDto:
        """
        Converts :class:`UserEntity` to :class:`UserDto`.

        Parameters:
        - entity: :class:`UserEntity`.

        Returns:
        - UserDto: :class:`UserDto` with the same data.
        """
        return UserDto(
            id=entity.id,
            login=entity.login.value,
            sessions_version=entity.sessions_version,
            role=self.roles_mapper.entity_to_dto(
                entity=entity.role
            ),
            settings=self.settings_mapper.entity_to_dto(
                entity=entity.settings
            ),
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    def entity_to_credentials_dto(
        self,
        entity: UserEntity
    ) -> UserCredentialsDto:
        """
        Converts :class:`UserEntity` to :class:`UserCredentialsDto`.

        Parameters:
        - entity: :class:`UserEntity`.

        Returns:
        - UserCredentialsDto: :class:`UserCredentialsDto` with the same data.
        """
        return UserCredentialsDto(
            id=entity.id,
            hashed_password=entity.hashed_password.value,
            salt=entity.salt.value,
            sessions_version=entity.sessions_version
        )

    def entities_to_dtos(
        self,
        entities: List[UserEntity]
    ) -> List[UserDto]:
        """
        Converts every :class:`UserEntity` to :class:`UserDto`.

        Parameters:
        - entities: :class:`UserEntity` objects.

        Returns:
        - List: :class:`UserDto` objects.
        """
        return [
            self.entity_to_dto(entity)
            for entity in entities
        ]

    def page_entity_to_dto(
        self,
        entity: UsersPageEntity
    ) -> UsersPageDto:
        """
        Converts :class:`UsersPageEntity` to :class:`UsersPageDto`.

        Parameters:
        - entity: :class:`UsersPageEntity`.

        Returns:
        - UsersPageDto: :class:`UsersPageDto` with the same data.
        """
        return UsersPageDto(
            users=self.entities_to_dtos(
                entities=entity.users
            ),
            total=entity.total,
            page=entity.page,
            pages=entity.pages
        )

    def get_page_dto_to_entity(
        self,
        dto: UsersGetPageDto
    ) -> UsersGetPageEntity:
        """
        Converts :class:`UsersGetPageDto` to :class:`UsersGetPageEntity`.

        Parameters:
        - dto: :class:`UsersGetPageDto` with the page, search and sorting.

        Returns:
        - UsersGetPageEntity: :class:`UsersGetPageEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return UsersGetPageEntity(
            page=PageNumber(dto.page),
            search=Search(dto.search) if dto.search is not None else None,
            sort_field=dto.sort_field,
            sort_direction=dto.sort_direction,
            limit=PageLimit(dto.limit)
        )

    def create_dto_to_entity(
        self,
        dto: UserCreateDto,
        hashed_password: str,
        salt: str,
        sessions_version: str
    ) -> UserCreateEntity:
        """
        Converts :class:`UserCreateDto` to :class:`UserCreateEntity`.

        Parameters:
        - dto: :class:`UserCreateDto` with the values of the new user.
        - hashed_password: Hashed password.
        - salt: User salt.
        - sessions_version: Version of the user's sessions.

        Returns:
        - UserCreateEntity: :class:`UserCreateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return UserCreateEntity(
            login=Login(dto.login),
            hashed_password=HashedPassword(hashed_password),
            salt=Salt(salt),
            sessions_version=sessions_version,
            role_id=dto.role_id
        )

    def update_dto_to_entity(
        self,
        user_id: int,
        dto: UserUpdateDto,
        hashed_password: Optional[str] = None,
        salt: Optional[str] = None,
        sessions_version: Optional[str] = None
    ) -> UserUpdateEntity:
        """
        Converts :class:`UserUpdateDto` to :class:`UserUpdateEntity`.

        Parameters:
        - user_id: ID of the user.
        - dto: :class:`UserUpdateDto` with the changed values.
        - hashed_password: Hashed password.
        - salt: Password hashing salt.
        - sessions_version: New version of the user's sessions (None keeps it).

        Returns:
        - UserUpdateEntity: :class:`UserUpdateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return UserUpdateEntity(
            id=user_id,
            login=Login(dto.login) if dto.login is not None else None,
            hashed_password=HashedPassword(hashed_password) if hashed_password is not None else None,
            salt=Salt(salt) if salt is not None else None,
            sessions_version=sessions_version,
            role_id=dto.role_id
        )
