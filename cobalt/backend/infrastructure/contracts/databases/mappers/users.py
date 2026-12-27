#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from domain.entities import (
    UserEntity,
    UserCreateEntity,
    UserUpdateEntity
)


class AbstractUsersRepositoryMapper(ABC):
    """
    Converts the users between database models and entities. Implemented by :class:`UsersRepositoryMapper`.
    """

    @abstractmethod
    def model_to_entity(
        self,
        model: Any
    ) -> UserEntity:
        """
        Converts a database row to :class:`UserEntity`.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - UserEntity: :class:`UserEntity` with the same data.
        """
        ...

    @abstractmethod
    def models_to_entities(
        self,
        models: List[Any]
    ) -> List[UserEntity]:
        """
        Converts every database row to :class:`UserEntity`.

        Parameters:
        - models: Rows loaded from the database.

        Returns:
        - List: :class:`UserEntity` objects.
        """
        ...

    @abstractmethod
    def create_entity_to_model(
        self,
        entity: UserCreateEntity
    ) -> Any:
        """
        Creates a database row from :class:`UserCreateEntity`.

        Parameters:
        - entity: :class:`UserCreateEntity` with the values of the new user.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...

    @abstractmethod
    def update_entity_to_model(
        self,
        model: Any,
        entity: UserUpdateEntity
    ) -> Any:
        """
        Writes the changed values of :class:`UserUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: Row loaded from the database.
        - entity: :class:`UserUpdateEntity` with the changed values.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...