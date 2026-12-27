#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any

from domain.entities import SettingsEntity, SettingsUpdateEntity


class AbstractSettingsRepositoryMapper(ABC):
    """
    Converts the settings between database models and entities. Implemented by :class:`SettingsRepositoryMapper`.
    """

    @abstractmethod
    def model_to_entity(
        self,
        model: Any
    ) -> SettingsEntity:
        """
        Converts a database row to :class:`SettingsEntity`.

        Parameters:
        - model: Row loaded from the database.

        Returns:
        - SettingsEntity: :class:`SettingsEntity` with the same data.
        """
        ...

    @abstractmethod
    def update_entity_to_model(
        self,
        model: Any,
        entity: SettingsUpdateEntity
    ) -> Any:
        """
        Writes the changed values of :class:`SettingsUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: Row loaded from the database.
        - entity: :class:`SettingsUpdateEntity` with the changed values.

        Returns:
        - Any: Row that is not saved yet.
        """
        ...