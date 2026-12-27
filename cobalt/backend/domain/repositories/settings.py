#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, Any

from domain.entities import SettingsEntity, SettingsUpdateEntity


class AbstractSettingsRepository(ABC):
    """
    Storage of the settings. The services depend on it and not on a database. Implemented by
    :class:`SettingsRepository`.
    """

    @abstractmethod
    async def update_one(
        self,
        user_id: int,
        entity: SettingsUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[SettingsEntity]:
        """
        Changes the settings of a user.

        Parameters:
        - user_id: ID of the user.
        - entity: :class:`SettingsUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - SettingsEntity: :class:`SettingsEntity` after the change, or None if it does not exist.
        """
        ...