#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from domain.entities import (
    ServerEntity,
    ServerCreateEntity,
    ServerUpdateEntity
)


class AbstractServersRepositoryMapper(ABC):
    """
    Converts the servers between database models and entities. Implemented by :class:`ServersRepositoryMapper`.
    """

    @abstractmethod
    def model_to_entity(
        self,
        model: Any
    ) -> ServerEntity:
        """
        Converts a database row to :class:`ServerEntity`.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - ServerEntity: :class:`ServerEntity` with the same data.
        """
        ...

    @abstractmethod
    def models_to_entities(
        self,
        models: List[Any]
    ) -> List[ServerEntity]:
        """
        Converts every database row to :class:`ServerEntity`.

        Parameters:
        - models: Rows loaded from the database.

        Returns:
        - List: :class:`ServerEntity` objects.
        """
        ...

    @abstractmethod
    def create_entity_to_model(
        self,
        entity: ServerCreateEntity
    ) -> Any:
        """
        Creates a database row from :class:`ServerCreateEntity`.

        Parameters:
        - entity: :class:`ServerCreateEntity` with the values of the new server.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...

    @abstractmethod
    def update_entity_to_model(
        self,
        model: Any,
        entity: ServerUpdateEntity
    ) -> Any:
        """
        Writes the changed values of :class:`ServerUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: Row loaded from the database.
        - entity: :class:`ServerUpdateEntity` with the changed values.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...