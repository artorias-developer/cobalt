#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from application.dtos import (
    RoleDto,
    RolesGetPageDto,
    RolesPageDto,
    RoleCreateDto,
    RoleUpdateDto
)


class AbstractRolesRouterMapper(ABC):
    """
    Converts the roles between DTOs and schemas of the API. Implemented by :class:`RolesRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: RoleDto
    ) -> Any:
        """
        Converts :class:`RoleDto` to a schema of the response.

        Parameters:
        - dto: :class:`RoleDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[RoleDto]
    ) -> List[Any]:
        """
        Converts several :class:`RoleDto` to schemas of the response.

        Parameters:
        - dtos: :class:`RoleDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...

    @abstractmethod
    def page_dto_to_schema(
        self,
        dto: RolesPageDto
    ) -> Any:
        """
        Converts :class:`RolesPageDto` to a schema of the response.

        Parameters:
        - dto: :class:`RolesPageDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def get_page_schema_to_dto(
        self,
        schema: Any
    ) -> RolesGetPageDto:
        """
        Converts a schema to :class:`RolesGetPageDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - RolesGetPageDto: :class:`RolesGetPageDto` with the same data.
        """
        ...

    @abstractmethod
    def create_schema_to_dto(
        self,
        schema: Any
    ) -> RoleCreateDto:
        """
        Converts a schema to :class:`RoleCreateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - RoleCreateDto: :class:`RoleCreateDto` with the same data.
        """
        ...

    @abstractmethod
    def update_schema_to_dto(
        self,
        schema: Any
    ) -> RoleUpdateDto:
        """
        Converts a schema to :class:`RoleUpdateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - RoleUpdateDto: :class:`RoleUpdateDto` with the same data.
        """
        ...
