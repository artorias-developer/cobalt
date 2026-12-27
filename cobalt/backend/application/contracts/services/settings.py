#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod

from application.dtos import (
    SettingsDto,
    SettingsUpdateDto
)


class AbstractSettingsService(ABC):
    """
    Settings of the users and the maintenance of the dashboard. Implemented by :class:`SettingsService`.
    """

    @abstractmethod
    async def update_one(
        self,
        user_id: int,
        dto: SettingsUpdateDto
    ) -> SettingsDto:
        """
        Changes the settings of a user.

        Parameters:
        - user_id: ID of the user.
        - dto: :class:`SettingsUpdateDto` with the changed values.

        Returns:
        - SettingsDto: :class:`SettingsDto` after the change.

        Raises:
        - NotFoundError: If the user does not exist, or if the user has no settings.
        """
        ...

    @abstractmethod
    async def clear_cache(self) -> None:
        """
        Clears the cache. The sessions stay valid.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        ...

    @abstractmethod
    async def clear_containers(self) -> None:
        """
        Removes the containers, images and directories that belong to no server.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If a server is being installed, or if a server is being upgraded.
        """
        ...
