#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from application.dtos import LoaderDto
from presentation.contracts.http.mappers import AbstractLoadersRouterMapper
from presentation.http.fastapi.v1.schemas import (
    LoaderSchema,
    LoaderShortSchema
)


class LoadersRouterMapper(AbstractLoadersRouterMapper):
    """
    Converts the loaders between DTOs and schemas of the API.
    """

    def dto_to_schema(
        self,
        dto: LoaderDto
    ) -> LoaderSchema:
        """
        Converts :class:`LoaderDto` to :class:`LoaderSchema`.

        Parameters:
        - dto: :class:`LoaderDto`.

        Returns:
        - LoaderSchema: :class:`LoaderSchema` with the same data.
        """
        return LoaderSchema(
            id=dto.id,
            game_id=dto.game_id,
            name=dto.name,
            versions=dto.versions,
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def dtos_to_schemas(
        self,
        dtos: List[LoaderDto]
    ) -> List[LoaderSchema]:
        """
        Converts every :class:`LoaderDto` to :class:`LoaderSchema`.

        Parameters:
        - dtos: :class:`LoaderDto` objects.

        Returns:
        - List: :class:`LoaderSchema` objects.
        """
        return [
            self.dto_to_schema(dto)
            for dto in dtos
        ]

    def dto_to_short_schema(
        self,
        dto: LoaderDto
    ) -> LoaderShortSchema:
        """
        Converts :class:`LoaderDto` to :class:`LoaderShortSchema`.

        Parameters:
        - dto: :class:`LoaderDto`.

        Returns:
        - LoaderShortSchema: :class:`LoaderShortSchema` with the same data.
        """
        return LoaderShortSchema(
            id=dto.id,
            game_id=dto.game_id,
            name=dto.name,
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )
