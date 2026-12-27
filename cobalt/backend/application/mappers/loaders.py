#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import (
    LoaderName,
    LoaderVersion
)
from domain.entities import (
    LoaderEntity,
    LoaderCreateEntity,
    LoaderUpdateEntity
)
from application.contracts.mappers import AbstractLoadersServiceMapper
from application.dtos import (
    LoaderDto,
    LoaderCreateDto,
    LoaderUpdateDto
)


class LoadersServiceMapper(AbstractLoadersServiceMapper):
    """
    Converts the loaders between entities and DTOs.
    """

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
        return LoaderDto(
            id=entity.id,
            game_id=entity.game_id,
            name=entity.name.value,
            versions=[version.value for version in entity.versions],
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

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
        return [
            self.entity_to_dto(entity)
            for entity in entities
        ]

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
        return LoaderCreateEntity(
            name=LoaderName(dto.name),
            versions=[LoaderVersion(version) for version in dto.versions]
        )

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
        return LoaderUpdateEntity(
            id=dto.id,
            name=LoaderName(dto.name) if dto.name is not None else None,
            versions=[LoaderVersion(version) for version in dto.versions] if dto.versions is not None else None
        )
