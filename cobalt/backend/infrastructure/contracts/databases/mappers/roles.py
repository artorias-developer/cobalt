#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from domain.entities import (
    RoleEntity,
    RoleCreateEntity,
    RoleUpdateEntity
)


class AbstractRolesRepositoryMapper(ABC):
    """
    Converts the roles between database models and entities. Implemented by :class:`RolesRepositoryMapper`.
    """

    @abstractmethod
    def model_to_entity(
        self,
        model: Any
    ) -> RoleEntity:
        """
        Converts a database row to :class:`RoleEntity`.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - RoleEntity: :class:`RoleEntity` with the same data.
        """
        ...

    @abstractmethod
    def models_to_entities(
        self,
        models: List[Any]
    ) -> List[RoleEntity]:
        """
        Converts every database row to :class:`RoleEntity`.

        Parameters:
        - models: Rows loaded from the database.

        Returns:
        - List: :class:`RoleEntity` objects.
        """
        ...

    @abstractmethod
    def create_entity_to_model(
        self,
        entity: RoleCreateEntity
    ) -> Any:
        """
        Creates a database row from :class:`RoleCreateEntity`.

        Parameters:
        - entity: :class:`RoleCreateEntity` with the values of the new role.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...

    @abstractmethod
    def update_entity_to_model(
        self,
        model: Any,
        entity: RoleUpdateEntity
    ) -> Any:
        """
        Writes the changed values of :class:`RoleUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: Row loaded from the database.
        - entity: :class:`RoleUpdateEntity` with the changed values.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...
