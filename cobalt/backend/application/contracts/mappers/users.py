#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, List

from domain.entities import (
    UserEntity,
    UsersPageEntity,
    UsersGetPageEntity,
    UserCreateEntity,
    UserUpdateEntity
)
from application.dtos import (
    UserDto,
    UserCredentialsDto,
    UsersPageDto,
    UsersGetPageDto,
    UserCreateDto,
    UserUpdateDto
)


class AbstractUsersServiceMapper(ABC):
    """
    Converts the users between entities and DTOs. Implemented by :class:`UsersServiceMapper`.
    """

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...
