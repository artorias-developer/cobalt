#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import (
    GameName,
    Search,
    PageNumber,
    PageLimit
)
from domain.entities import (
    GameEntity,
    GameShortEntity,
    GamesPageEntity,
    GamesGetPageEntity,
    GameCreateEntity,
    GameUpdateEntity
)
from application.contracts.mappers import (
    AbstractGamesServiceMapper,
    AbstractLoadersServiceMapper
)
from application.dtos import (
    GameDto,
    GameShortDto,
    GamesPageDto,
    GamesGetPageDto,
    GameCreateDto,
    GameUpdateDto
)


class GamesServiceMapper(AbstractGamesServiceMapper):
    """
    Converts the games between entities and DTOs.
    """
    loaders_mapper: AbstractLoadersServiceMapper

    def __init__(
        self,
        loaders_mapper: AbstractLoadersServiceMapper
    ):
        self.loaders_mapper = loaders_mapper
        
    def entity_to_dto(
        self,
        entity: GameEntity
    ) -> GameDto:
        """
        Converts :class:`GameEntity` to :class:`GameDto`.

        Parameters:
        - entity: :class:`GameEntity`.

        Returns:
        - GameDto: :class:`GameDto` with the same data.
        """
        return GameDto(
            id=entity.id,
            name=entity.name.value,
            loaders=self.loaders_mapper.entities_to_dtos(
                entities=entity.loaders
            ),
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    def short_entity_to_dto(
        self,
        entity: GameShortEntity
    ) -> GameShortDto:
        """
        Converts :class:`GameShortEntity` to :class:`GameShortDto`.

        Parameters:
        - entity: :class:`GameShortEntity`.

        Returns:
        - GameShortDto: :class:`GameShortDto` with the same data.
        """
        return GameShortDto(
            id=entity.id,
            name=entity.name.value,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    def entities_to_dtos(
        self,
        entities: List[GameEntity]
    ) -> List[GameDto]:
        """
        Converts every :class:`GameEntity` to :class:`GameDto`.

        Parameters:
        - entities: :class:`GameEntity` objects.

        Returns:
        - List: :class:`GameDto` objects.
        """
        return [
            self.entity_to_dto(entity)
            for entity in entities
        ]

    def page_entity_to_dto(
        self,
        entity: GamesPageEntity
    ) -> GamesPageDto:
        """
        Converts :class:`GamesPageEntity` to :class:`GamesPageDto`.

        Parameters:
        - entity: :class:`GamesPageEntity`.

        Returns:
        - GamesPageDto: :class:`GamesPageDto` with the same data.
        """
        return GamesPageDto(
            games=self.entities_to_dtos(
                entities=entity.games
            ),
            total=entity.total,
            page=entity.page,
            pages=entity.pages
        )

    def get_page_dto_to_entity(
        self,
        dto: GamesGetPageDto
    ) -> GamesGetPageEntity:
        """
        Converts :class:`GamesGetPageDto` to :class:`GamesGetPageEntity`.

        Parameters:
        - dto: :class:`GamesGetPageDto` with the page, search and sorting.

        Returns:
        - GamesGetPageEntity: :class:`GamesGetPageEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return GamesGetPageEntity(
            page=PageNumber(dto.page),
            search=Search(dto.search) if dto.search is not None else None,
            sort_field=dto.sort_field,
            sort_direction=dto.sort_direction,
            limit=PageLimit(dto.limit)
        )

    def create_dto_to_entity(
        self,
        dto: GameCreateDto
    ) -> GameCreateEntity:
        """
        Converts :class:`GameCreateDto` to :class:`GameCreateEntity`.

        Parameters:
        - dto: :class:`GameCreateDto` with the values of the new game.

        Returns:
        - GameCreateEntity: :class:`GameCreateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return GameCreateEntity(
            name=GameName(dto.name)
        )

    def update_dto_to_entity(
        self,
        game_id: int,
        dto: GameUpdateDto
    ) -> GameUpdateEntity:
        """
        Converts :class:`GameUpdateDto` to :class:`GameUpdateEntity`.

        Parameters:
        - game_id: ID of the game.
        - dto: :class:`GameUpdateDto` with the changed values.

        Returns:
        - GameUpdateEntity: :class:`GameUpdateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return GameUpdateEntity(
            id=game_id,
            name=GameName(dto.name)
        )
