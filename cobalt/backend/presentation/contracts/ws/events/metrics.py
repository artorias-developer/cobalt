#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.ws.routers import AbstractWsRouter


class AbstractWsMetricsEvents(AbstractWsRouter, ABC):
    """
    WebSocket events of the metrics. Implemented by :class:`WsMetricsEvents`.
    """

    @abstractmethod
    async def subscribe_host_cpu(self, *args: Any, **kwargs: Any) -> None:
        """
        Starts sending the CPU load of the host to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_host_cpu(self, *args: Any, **kwargs: Any) -> None:
        """
        Stops sending the CPU load of the host to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_host_ram(self, *args: Any, **kwargs: Any) -> None:
        """
        Starts sending the memory usage of the host to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_host_ram(self, *args: Any, **kwargs: Any) -> None:
        """
        Stops sending the memory usage of the host to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_server_cpu(self, *args: Any, **kwargs: Any) -> None:
        """
        Starts sending the CPU load of a server to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_server_cpu(self, *args: Any, **kwargs: Any) -> None:
        """
        Stops sending the CPU load of a server to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_server_ram(self, *args: Any, **kwargs: Any) -> None:
        """
        Starts sending the memory usage of a server to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_server_ram(self, *args: Any, **kwargs: Any) -> None:
        """
        Stops sending the memory usage of a server to a connection.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...
