#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any, List

from application.dtos import (
    UserDto,
    UsersGetPageDto,
    UsersPageDto,
    UserCreateDto,
    UserUpdateDto
)


class AbstractUsersRouterMapper(ABC):
    """
    Converts the users between DTOs and schemas of the API. Implemented by :class:`UsersRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: UserDto
    ) -> Any:
        """
        Converts :class:`UserDto` to a schema of the response.

        Parameters:
        - dto: :class:`UserDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dto_to_me_schema(
        self,
        dto: UserDto
    ) -> Any:
        """
        Converts :class:`UserDto` to a schema of the response.

        Parameters:
        - dto: :class:`UserDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[UserDto]
    ) -> List[Any]:
        """
        Converts several :class:`UserDto` to schemas of the response.

        Parameters:
        - dtos: :class:`UserDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...

    @abstractmethod
    def page_dto_to_schema(
        self,
        dto: UsersPageDto
    ) -> Any:
        """
        Converts :class:`UsersPageDto` to a schema of the response.

        Parameters:
        - dto: :class:`UsersPageDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def get_page_schema_to_dto(
        self,
        schema: Any
    ) -> UsersGetPageDto:
        """
        Converts a schema to :class:`UsersGetPageDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - UsersGetPageDto: :class:`UsersGetPageDto` with the same data.
        """
        ...

    @abstractmethod
    def create_schema_to_dto(
        self,
        schema: Any
    ) -> UserCreateDto:
        """
        Converts a schema to :class:`UserCreateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - UserCreateDto: :class:`UserCreateDto` with the same data.
        """
        ...

    @abstractmethod
    def update_schema_to_dto(
        self,
        schema: Any
    ) -> UserUpdateDto:
        """
        Converts a schema to :class:`UserUpdateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - UserUpdateDto: :class:`UserUpdateDto` with the same data.
        """
        ...
