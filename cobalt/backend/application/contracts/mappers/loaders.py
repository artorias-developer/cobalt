#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from domain.entities import (
    LoaderEntity,
    LoaderCreateEntity,
    LoaderUpdateEntity
)
from application.dtos import (
    LoaderDto,
    LoaderCreateDto,
    LoaderUpdateDto,
)


class AbstractLoadersServiceMapper(ABC):
    """
    Converts the loaders between entities and DTOs. Implemented by :class:`LoadersServiceMapper`.
    """

    @abstractmethod
    def entity_to_dto(
        self,
        entity: LoaderEntity
    ) -> LoaderDto:
        """
        Converts :class:`LoaderEntity` to :class:`LoaderDto`.

        Parameters:
        - entity: :class:`LoaderEntity`.

        Returns:
        - LoaderDto: :class:`LoaderDto` with the same data.
        """
        ...

    @abstractmethod
    def entities_to_dtos(
        self,
        entities: List[LoaderEntity]
    ) -> List[LoaderDto]:
        """
        Converts every :class:`LoaderEntity` to :class:`LoaderDto`.

        Parameters:
        - entities: :class:`LoaderEntity` objects.

        Returns:
        - List: :class:`LoaderDto` objects.
        """
        ...

    @abstractmethod
    def create_dto_to_entity(
        self,
        dto: LoaderCreateDto
    ) -> LoaderCreateEntity:
        """
        Converts :class:`LoaderCreateDto` to :class:`LoaderCreateEntity`.

        Parameters:
        - dto: :class:`LoaderCreateDto` with the values of the new loader.

        Returns:
        - LoaderCreateEntity: :class:`LoaderCreateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        ...

    @abstractmethod
    def update_dto_to_entity(
        self,
        dto: LoaderUpdateDto
    ) -> LoaderUpdateEntity:
        """
        Converts :class:`LoaderUpdateDto` to :class:`LoaderUpdateEntity`.

        Parameters:
        - dto: :class:`LoaderUpdateDto` with the changed values.

        Returns:
        - LoaderUpdateEntity: :class:`LoaderUpdateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        ...
