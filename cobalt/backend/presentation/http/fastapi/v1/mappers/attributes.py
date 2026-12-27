#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from application.dtos import (
    AttributeDto,
    AttributesGetPageDto,
    AttributesPageDto,
    AttributeCreateDto,
    AttributeUpdateDto
)
from presentation.contracts.http.mappers import AbstractAttributesRouterMapper
from presentation.http.fastapi.v1.schemas import (
    AttributeSchema,
    AttributesGetPageSchema,
    AttributesPageSchema,
    AttributeCreateSchema,
    AttributeUpdateSchema,
    AttributesUpdateSchema
)


class AttributesRouterMapper(AbstractAttributesRouterMapper):
    """
    Converts the attributes between DTOs and schemas of the API.
    """

    def dto_to_schema(
        self,
        dto: AttributeDto
    ) -> AttributeSchema:
        """
        Converts :class:`AttributeDto` to :class:`AttributeSchema`.

        Parameters:
        - dto: :class:`AttributeDto`.

        Returns:
        - AttributeSchema: :class:`AttributeSchema` with the same data.
        """
        return AttributeSchema(
            id=dto.id,
            server_id=dto.server_id,
            key=dto.key,
            value=dto.value,
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def dtos_to_schemas(
        self,
        dtos: List[AttributeDto]
    ) -> List[AttributeSchema]:
        """
        Converts every :class:`AttributeDto` to :class:`AttributeSchema`.

        Parameters:
        - dtos: :class:`AttributeDto` objects.

        Returns:
        - List: :class:`AttributeSchema` objects.
        """
        return [
            self.dto_to_schema(dto)
            for dto in dtos
        ]

    def page_dto_to_schema(
        self,
        dto: AttributesPageDto
    ) -> AttributesPageSchema:
        """
        Converts :class:`AttributesPageDto` to :class:`AttributesPageSchema`.

        Parameters:
        - dto: :class:`AttributesPageDto`.

        Returns:
        - AttributesPageSchema: :class:`AttributesPageSchema` with the same data.
        """
        return AttributesPageSchema(
            attributes=self.dtos_to_schemas(
                dtos=dto.attributes
            ),
            total=dto.total,
            page=dto.page,
            pages=dto.pages
        )

    def get_page_schema_to_dto(
        self,
        schema: AttributesGetPageSchema
    ) -> AttributesGetPageDto:
        """
        Converts :class:`AttributesGetPageSchema` to :class:`AttributesGetPageDto`.

        Parameters:
        - schema: :class:`AttributesGetPageSchema` with the page, search and sorting.

        Returns:
        - AttributesGetPageDto: :class:`AttributesGetPageDto` with the same data.
        """
        return AttributesGetPageDto(
            page=schema.page,
            search=schema.search,
            sort_field=schema.sort_field,
            sort_direction=schema.sort_direction,
            limit=schema.limit
        )

    def create_schema_to_dto(
        self,
        schema: AttributeCreateSchema
    ) -> AttributeCreateDto:
        """
        Converts :class:`AttributeCreateSchema` to :class:`AttributeCreateDto`.

        Parameters:
        - schema: :class:`AttributeCreateSchema` with the values of the new attribute.

        Returns:
        - AttributeCreateDto: :class:`AttributeCreateDto` with the same data.
        """
        return AttributeCreateDto(
            key=schema.key,
            value=schema.value
        )

    def create_schemas_to_dtos(
        self,
        schemas: List[AttributeCreateSchema]
    ) -> List[AttributeCreateDto]:
        """
        Converts every :class:`AttributeCreateSchema` to :class:`AttributeCreateDto`.

        Parameters:
        - schemas: :class:`AttributeCreateSchema` objects.

        Returns:
        - List: :class:`AttributeCreateDto` objects.
        """
        return [
            self.create_schema_to_dto(schema)
            for schema in schemas
        ]

    def update_schema_to_dto(
        self,
        attribute_id: int,
        schema: AttributeUpdateSchema
    ) -> AttributeUpdateDto:
        """
        Converts :class:`AttributeUpdateSchema` to :class:`AttributeUpdateDto`.

        Parameters:
        - attribute_id: ID of the attribute.
        - schema: :class:`AttributeUpdateSchema` with the changed values.

        Returns:
        - AttributeUpdateDto: :class:`AttributeUpdateDto` with the same data.
        """
        return AttributeUpdateDto(
            id=attribute_id,
            key=schema.key,
            value=schema.value
        )

    def update_schemas_to_dtos(
        self,
        schemas: List[AttributesUpdateSchema]
    ) -> List[AttributeUpdateDto]:
        """
        Converts every :class:`AttributesUpdateSchema` to :class:`AttributeUpdateDto`.

        Parameters:
        - schemas: :class:`AttributesUpdateSchema` objects.

        Returns:
        - List: :class:`AttributeUpdateDto` objects.
        """
        return [
            AttributeUpdateDto(
                id=schema.id,
                key=schema.key,
                value=schema.value
            )
            for schema in schemas
        ]
