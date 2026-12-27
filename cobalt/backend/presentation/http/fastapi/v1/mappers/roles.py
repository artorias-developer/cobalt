#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from application.dtos import (
    RoleDto,
    RolesGetPageDto,
    RolesPageDto,
    RoleCreateDto,
    RoleUpdateDto
)
from presentation.contracts.http.mappers import AbstractRolesRouterMapper
from presentation.http.fastapi.v1.schemas import (
    RoleSchema,
    RolesGetPageSchema,
    RolesPageSchema,
    RoleCreateSchema,
    RoleUpdateSchema
)


class RolesRouterMapper(AbstractRolesRouterMapper):
    """
    Converts the roles between DTOs and schemas of the API.
    """

    def dto_to_schema(
        self,
        dto: RoleDto
    ) -> RoleSchema:
        """
        Converts :class:`RoleDto` to :class:`RoleSchema`.

        Parameters:
        - dto: :class:`RoleDto`.

        Returns:
        - RoleSchema: :class:`RoleSchema` with the same data.
        """
        return RoleSchema(
            id=dto.id,
            name=dto.name,
            permissions=dto.permissions,
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def dtos_to_schemas(
        self,
        dtos: List[RoleDto]
    ) -> List[RoleSchema]:
        """
        Converts every :class:`RoleDto` to :class:`RoleSchema`.

        Parameters:
        - dtos: :class:`RoleDto` objects.

        Returns:
        - List: :class:`RoleSchema` objects.
        """
        return [
            self.dto_to_schema(dto)
            for dto in dtos
        ]

    def page_dto_to_schema(
        self,
        dto: RolesPageDto
    ) -> RolesPageSchema:
        """
        Converts :class:`RolesPageDto` to :class:`RolesPageSchema`.

        Parameters:
        - dto: :class:`RolesPageDto`.

        Returns:
        - RolesPageSchema: :class:`RolesPageSchema` with the same data.
        """
        return RolesPageSchema(
            roles=self.dtos_to_schemas(
                dtos=dto.roles
            ),
            total=dto.total,
            page=dto.page,
            pages=dto.pages
        )

    def get_page_schema_to_dto(
        self,
        schema: RolesGetPageSchema
    ) -> RolesGetPageDto:
        """
        Converts :class:`RolesGetPageSchema` to :class:`RolesGetPageDto`.

        Parameters:
        - schema: :class:`RolesGetPageSchema` with the page, search and sorting.

        Returns:
        - RolesGetPageDto: :class:`RolesGetPageDto` with the same data.
        """
        return RolesGetPageDto(
            page=schema.page,
            search=schema.search,
            sort_field=schema.sort_field,
            sort_direction=schema.sort_direction,
            limit=schema.limit
        )

    def create_schema_to_dto(
        self,
        schema: RoleCreateSchema
    ) -> RoleCreateDto:
        """
        Converts :class:`RoleCreateSchema` to :class:`RoleCreateDto`.

        Parameters:
        - schema: :class:`RoleCreateSchema` with the values of the new role.

        Returns:
        - RoleCreateDto: :class:`RoleCreateDto` with the same data.
        """
        return RoleCreateDto(
            name=schema.name,
            permissions=schema.permissions
        )

    def update_schema_to_dto(
        self,
        schema: RoleUpdateSchema
    ) -> RoleUpdateDto:
        """
        Converts :class:`RoleUpdateSchema` to :class:`RoleUpdateDto`.

        Parameters:
        - schema: :class:`RoleUpdateSchema` with the changed values.

        Returns:
        - RoleUpdateDto: :class:`RoleUpdateDto` with the same data.
        """
        return RoleUpdateDto(
            name=schema.name,
            permissions=schema.permissions
        )
