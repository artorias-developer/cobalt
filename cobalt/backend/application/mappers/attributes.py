#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import (
    AttributeKey,
    Search,
    PageNumber,
    PageLimit,
    Batch
)
from domain.entities import (
    AttributeEntity,
    AttributesPageEntity,
    AttributesGetPageEntity,
    AttributeCreateEntity,
    AttributeUpdateEntity
)
from application.contracts.mappers import AbstractAttributesServiceMapper
from application.dtos import (
    AttributeDto,
    AttributesPageDto,
    AttributesGetPageDto,
    AttributeCreateDto,
    AttributeUpdateDto
)


class AttributesServiceMapper(AbstractAttributesServiceMapper):
    """
    Converts the attributes between entities and DTOs.
    """

    def entity_to_dto(
        self,
        entity: AttributeEntity
    ) -> AttributeDto:
        """
        Converts :class:`AttributeEntity` to :class:`AttributeDto`.

        Parameters:
        - entity: :class:`AttributeEntity`.

        Returns:
        - AttributeDto: :class:`AttributeDto` with the same data.
        """
        return AttributeDto(
            id=entity.id,
            server_id=entity.server_id,
            key=entity.key.value,
            value=entity.value,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    def entities_to_dtos(
        self,
        entities: List[AttributeEntity]
    ) -> List[AttributeDto]:
        """
        Converts every :class:`AttributeEntity` to :class:`AttributeDto`.

        Parameters:
        - entities: :class:`AttributeEntity` objects.

        Returns:
        - List: :class:`AttributeDto` objects.
        """
        return [
            self.entity_to_dto(entity)
            for entity in entities
        ]

    def page_entity_to_dto(
        self,
        entity: AttributesPageEntity
    ) -> AttributesPageDto:
        """
        Converts :class:`AttributesPageEntity` to :class:`AttributesPageDto`.

        Parameters:
        - entity: :class:`AttributesPageEntity`.

        Returns:
        - AttributesPageDto: :class:`AttributesPageDto` with the same data.
        """
        return AttributesPageDto(
            attributes=self.entities_to_dtos(
                entities=entity.attributes
            ),
            total=entity.total,
            page=entity.page,
            pages=entity.pages
        )

    def get_page_dto_to_entity(
        self,
        dto: AttributesGetPageDto
    ) -> AttributesGetPageEntity:
        """
        Converts :class:`AttributesGetPageDto` to :class:`AttributesGetPageEntity`.

        Parameters:
        - dto: :class:`AttributesGetPageDto` with the page, search and sorting.

        Returns:
        - AttributesGetPageEntity: :class:`AttributesGetPageEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return AttributesGetPageEntity(
            page=PageNumber(dto.page),
            search=Search(dto.search) if dto.search is not None else None,
            sort_field=dto.sort_field,
            sort_direction=dto.sort_direction,
            limit=PageLimit(dto.limit)
        )

    def create_dto_to_entity(
        self,
        dto: AttributeCreateDto
    ) -> AttributeCreateEntity:
        """
        Converts :class:`AttributeCreateDto` to :class:`AttributeCreateEntity`.

        Parameters:
        - dto: :class:`AttributeCreateDto` with the values of the new attribute.

        Returns:
        - AttributeCreateEntity: :class:`AttributeCreateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return AttributeCreateEntity(
            key=AttributeKey(dto.key),
            value=dto.value
        )

    def create_dtos_to_entities(
        self,
        dtos: List[AttributeCreateDto]
    ) -> Batch[AttributeCreateEntity]:
        """
        Converts every :class:`AttributeCreateDto` to :class:`AttributeCreateEntity`.

        Parameters:
        - dtos: :class:`AttributeCreateDto` objects.

        Returns:
        - Batch: Batch of :class:`AttributeCreateEntity` objects.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        """
        return Batch([
            self.create_dto_to_entity(dto)
            for dto in dtos
        ])

    def update_dto_to_entity(
        self,
        dto: AttributeUpdateDto
    ) -> AttributeUpdateEntity:
        """
        Converts :class:`AttributeUpdateDto` to :class:`AttributeUpdateEntity`.

        Parameters:
        - dto: :class:`AttributeUpdateDto` with the changed values.

        Returns:
        - AttributeUpdateEntity: :class:`AttributeUpdateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return AttributeUpdateEntity(
            id=dto.id,
            key=AttributeKey(dto.key) if dto.key is not None else None,
            value=dto.value
        )

    def update_dtos_to_entities(
        self,
        dtos: List[AttributeUpdateDto]
    ) -> Batch[AttributeUpdateEntity]:
        """
        Converts every :class:`AttributeUpdateDto` to :class:`AttributeUpdateEntity`.

        Parameters:
        - dtos: :class:`AttributeUpdateDto` objects.

        Returns:
        - Batch: Batch of :class:`AttributeUpdateEntity` objects.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        """
        return Batch([
            self.update_dto_to_entity(dto)
            for dto in dtos
        ])
