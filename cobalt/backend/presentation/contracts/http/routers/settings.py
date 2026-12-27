#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpSettingsRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the settings. Implemented by :class:`HttpSettingsRouter`.
    """

    @abstractmethod
    async def update_me(self, *args: Any, **kwargs: Any) -> Any:
        """
        Changes the settings of the signed-in user.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the user does not exist, or if the user has no settings.
        """
        ...

    @abstractmethod
    async def clear_cache(self, *args: Any, **kwargs: Any) -> Any:
        """
        Clears the cache. The sessions stay valid.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        ...

    @abstractmethod
    async def clear_containers(self, *args: Any, **kwargs: Any) -> Any:
        """
        Removes the containers, images and directories that belong to no server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If a server is being installed, or if a server is being upgraded.
        """
        ...
