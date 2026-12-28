#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from application.dtos import (
    GameDto,
    GameShortDto,
    GamesGetPageDto,
    GamesPageDto
)
from presentation.contracts.http.mappers import (
    AbstractGamesRouterMapper,
    AbstractLoadersRouterMapper
)
from presentation.http.fastapi.v1.schemas import (
    GameSchema,
    GameShortSchema,
    GamesGetPageSchema,
    GamesPageSchema
)


class GamesRouterMapper(AbstractGamesRouterMapper):
    """
    Converts the games between DTOs and schemas of the API.
    """
    loaders_mapper: AbstractLoadersRouterMapper

    def __init__(
        self,
        loaders_mapper: AbstractLoadersRouterMapper
    ):
        self.loaders_mapper = loaders_mapper

    def dto_to_schema(
        self,
        dto: GameDto
    ) -> GameSchema:
        """
        Converts :class:`GameDto` to :class:`GameSchema`.

        Parameters:
        - dto: :class:`GameDto`.

        Returns:
        - GameSchema: :class:`GameSchema` with the same data.
        """
        return GameSchema(
            id=dto.id,
            name=dto.name,
            loaders=self.loaders_mapper.dtos_to_schemas(
                dtos=dto.loaders
            ),
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def dtos_to_schemas(
        self,
        dtos: List[GameDto]
    ) -> List[GameSchema]:
        """
        Converts every :class:`GameDto` to :class:`GameSchema`.

        Parameters:
        - dtos: :class:`GameDto` objects.

        Returns:
        - List: :class:`GameSchema` objects.
        """
        return [
            self.dto_to_schema(dto)
            for dto in dtos
        ]

    def dto_to_short_schema(
        self,
        dto: GameShortDto
    ) -> GameShortSchema:
        """
        Converts :class:`GameShortDto` to :class:`GameShortSchema`.

        Parameters:
        - dto: :class:`GameShortDto`.

        Returns:
        - GameShortSchema: :class:`GameShortSchema` with the same data.
        """
        return GameShortSchema(
            id=dto.id,
            name=dto.name,
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def page_dto_to_schema(
        self,
        dto: GamesPageDto
    ) -> GamesPageSchema:
        """
        Converts :class:`GamesPageDto` to :class:`GamesPageSchema`.

        Parameters:
        - dto: :class:`GamesPageDto`.

        Returns:
        - GamesPageSchema: :class:`GamesPageSchema` with the same data.
        """
        return GamesPageSchema(
            games=self.dtos_to_schemas(
                dtos=dto.games
            ),
            total=dto.total,
            page=dto.page,
            pages=dto.pages
        )

    def get_page_schema_to_dto(
        self,
        schema: GamesGetPageSchema
    ) -> GamesGetPageDto:
        """
        Converts :class:`GamesGetPageSchema` to :class:`GamesGetPageDto`.

        Parameters:
        - schema: :class:`GamesGetPageSchema` with the page, search and sorting.

        Returns:
        - GamesGetPageDto: :class:`GamesGetPageDto` with the same data.
        """
        return GamesGetPageDto(
            page=schema.page,
            search=schema.search,
            sort_field=schema.sort_field,
            sort_direction=schema.sort_direction,
            limit=schema.limit
        )
