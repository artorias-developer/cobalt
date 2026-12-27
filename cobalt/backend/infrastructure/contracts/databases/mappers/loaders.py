#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from domain.entities import (
    LoaderEntity,
    LoaderCreateEntity,
    LoaderUpdateEntity
)


class AbstractLoadersRepositoryMapper(ABC):
    """
    Converts the loaders between database models and entities. Implemented by :class:`LoadersRepositoryMapper`.
    """

    @abstractmethod
    def model_to_entity(
        self,
        model: Any
    ) -> LoaderEntity:
        """
        Converts a database row to :class:`LoaderEntity`.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` with the same data.
        """
        ...

    @abstractmethod
    def models_to_entities(
        self,
        models: List[Any]
    ) -> List[LoaderEntity]:
        """
        Converts every database row to :class:`LoaderEntity`.

        Parameters:
        - models: Rows loaded from the database.

        Returns:
        - List: :class:`LoaderEntity` objects.
        """
        ...

    @abstractmethod
    def create_entity_to_model(
        self,
        game_id: int,
        entity: LoaderCreateEntity
    ) -> Any:
        """
        Creates a database row from :class:`LoaderCreateEntity`.

        Parameters:
        - game_id: ID of the game.
        - entity: :class:`LoaderCreateEntity` with the values of the new loader.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...

    @abstractmethod
    def update_entity_to_model(
        self,
        model: Any,
        entity: LoaderUpdateEntity
    ) -> Any:
        """
        Writes the changed values of :class:`LoaderUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: Row loaded from the database.
        - entity: :class:`LoaderUpdateEntity` with the changed values.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...
