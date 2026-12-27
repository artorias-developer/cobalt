#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpLogsRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the logs. Implemented by :class:`HttpLogsRouter`.
    """

    @abstractmethod
    async def host_all(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the latest log lines of the dashboard.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist, or if the dashboard has not written any logs.
        """
        ...

    @abstractmethod
    async def server_all(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the latest console lines of a server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, if the container does not exist, or if the server has not written
          any logs.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        ...