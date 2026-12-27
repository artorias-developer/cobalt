#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from domain.entities import (
    GameEntity,
    GameShortEntity,
    GameCreateEntity,
    GameUpdateEntity
)


class AbstractGamesRepositoryMapper(ABC):
    """
    Converts the games between database models and entities. Implemented by :class:`GamesRepositoryMapper`.
    """

    @abstractmethod
    def model_to_entity(
        self,
        model: Any
    ) -> GameEntity:
        """
        Converts a database row to :class:`GameEntity`.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - GameEntity: :class:`GameEntity` with the same data.
        """
        ...

    @abstractmethod
    def model_to_short_entity(
        self,
        model: Any
    ) -> GameShortEntity:
        """
        Converts a database row to :class:`GameShortEntity`, without loaders.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - GameShortEntity: :class:`GameShortEntity` with the same data.
        """
        ...

    @abstractmethod
    def models_to_entities(
        self,
        models: List[Any]
    ) -> List[GameEntity]:
        """
        Converts every database row to :class:`GameEntity`.

        Parameters:
        - models: Rows loaded from the database.

        Returns:
        - List: :class:`GameEntity` objects.
        """
        ...

    @abstractmethod
    def create_entity_to_model(
        self,
        entity: GameCreateEntity
    ) -> Any:
        """
        Creates a database row from :class:`GameCreateEntity`.

        Parameters:
        - entity: :class:`GameCreateEntity` with the values of the new game.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...

    @abstractmethod
    def update_entity_to_model(
        self,
        model: Any,
        entity: GameUpdateEntity
    ) -> Any:
        """
        Writes the changed values of :class:`GameUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: Row loaded from the database.
        - entity: :class:`GameUpdateEntity` with the changed values.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...