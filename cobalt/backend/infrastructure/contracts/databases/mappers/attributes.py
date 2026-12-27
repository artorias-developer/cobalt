#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from domain.entities import (
    AttributeEntity,
    AttributeCreateEntity,
    AttributeUpdateEntity
)


class AbstractAttributesRepositoryMapper(ABC):
    """
    Converts the attributes between database models and entities. Implemented by :class:`AttributesRepositoryMapper`.
    """

    @abstractmethod
    def model_to_entity(
        self,
        model: Any
    ) -> AttributeEntity:
        """
        Converts a database row to :class:`AttributeEntity`.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - AttributeEntity: :class:`AttributeEntity` with the same data.
        """
        ...

    @abstractmethod
    def models_to_entities(
        self,
        models: List[Any]
    ) -> List[AttributeEntity]:
        """
        Converts every database row to :class:`AttributeEntity`.

        Parameters:
        - models: Rows loaded from the database.

        Returns:
        - List: :class:`AttributeEntity` objects.
        """
        ...

    @abstractmethod
    def create_entity_to_model(
        self,
        server_id: int,
        entity: AttributeCreateEntity
    ) -> Any:
        """
        Creates a database row from :class:`AttributeCreateEntity`.

        Parameters:
        - server_id: ID of the server.
        - entity: :class:`AttributeCreateEntity` with the values of the new attribute.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...

    @abstractmethod
    def create_entities_to_models(
        self,
        server_id: int,
        entities: List[AttributeCreateEntity]
    ) -> List[Any]:
        """
        Creates database rows from :class:`AttributeCreateEntity`.

        Parameters:
        - server_id: ID of the server.
        - entities: :class:`AttributeCreateEntity` objects.

        Returns:
        - List: Rows that are not saved yet.
        """
        ...

    @abstractmethod
    def update_entity_to_model(
        self,
        model: Any,
        entity: AttributeUpdateEntity
    ) -> Any:
        """
        Writes the changed values of :class:`AttributeUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: Row loaded from the database.
        - entity: :class:`AttributeUpdateEntity` with the changed values.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...

    @abstractmethod
    def update_entities_to_models(
        self,
        models: List[Any],
        entities: List[AttributeUpdateEntity]
    ) -> List[Any]:
        """
        Writes the changed values of :class:`AttributeUpdateEntity` into the rows. A value that is None is skipped.

        Parameters:
        - models: Rows loaded from the database.
        - entities: :class:`AttributeUpdateEntity` objects.

        Returns:
        - List: Rows that are not saved yet.
        """
        ...