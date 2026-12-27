#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.ws.routers import AbstractWsRouter


class AbstractWsLogsEvents(AbstractWsRouter, ABC):
    """
    WebSocket events of the logs. Implemented by :class:`WsLogsEvents`.
    """

    @abstractmethod
    async def subscribe_host(self, *args: Any, **kwargs: Any) -> None:
        """
        Starts sending the new log lines of the host to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_server(self, *args: Any, **kwargs: Any) -> None:
        """
        Starts sending the new log lines of a server to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        ...

    @abstractmethod
    async def unsubscribe_host(self, *args: Any, **kwargs: Any) -> None:
        """
        Stops sending the new log lines of the host to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_server(self, *args: Any, **kwargs: Any) -> None:
        """
        Stops sending the new log lines of a server to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...
