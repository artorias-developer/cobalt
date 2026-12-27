#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from domain.value_objects import Batch
from domain.entities import (
    AttributeEntity,
    AttributesPageEntity,
    AttributesGetPageEntity,
    AttributeCreateEntity,
    AttributeUpdateEntity
)
from application.dtos import (
    AttributeDto,
    AttributesPageDto,
    AttributesGetPageDto,
    AttributeCreateDto,
    AttributeUpdateDto
)


class AbstractAttributesServiceMapper(ABC):
    """
    Converts the attributes between entities and DTOs. Implemented by :class:`AttributesServiceMapper`.
    """

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...
