#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from domain.entities import (
    GameEntity,
    GameShortEntity,
    GamesPageEntity,
    GamesGetPageEntity,
    GameCreateEntity,
    GameUpdateEntity
)
from application.dtos import (
    GameDto,
    GameShortDto,
    GamesPageDto,
    GamesGetPageDto,
    GameCreateDto,
    GameUpdateDto
)


class AbstractGamesServiceMapper(ABC):
    """
    Converts the games between entities and DTOs. Implemented by :class:`GamesServiceMapper`.
    """

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...
