#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import List

from application.dtos import (
    LogDto,
    LogsSubscribeServerDto,
    LogsUnsubscribeServerDto
)


class AbstractLogsService(ABC):
    """
    Logs of the dashboard and of the game servers: the history and the live lines. Implemented by :class:`LogsService`.
    """

    @abstractmethod
    async def host_all(self) -> List[LogDto]:
        """
        Gets the latest log lines of the dashboard.

        Parameters:
        - None.

        Returns:
        - List: :class:`LogDto` objects, from old to new.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist, or if the dashboard has not written any logs.
        """
        ...

    @abstractmethod
    async def server_all(
        self,
        server_id: int
    ) -> List[LogDto]:
        """
        Gets the latest console lines of a server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - List: :class:`LogDto` objects, from old to new.

        Raises:
        - NotFoundError: If the server does not exist, if the container does not exist, or if the server has not written
          any logs.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        ...

    @abstractmethod
    async def subscribe_host(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the new log lines of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_server(
        self,
        connection_id: int,
        dto: LogsSubscribeServerDto
    ) -> None:
        """
        Starts sending the new log lines of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`LogsSubscribeServerDto`.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        ...

    @abstractmethod
    async def unsubscribe_host(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the new log lines of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_server(
        self,
        connection_id: int,
        dto: LogsUnsubscribeServerDto
    ) -> None:
        """
        Stops sending the new log lines of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`LogsUnsubscribeServerDto`.

        Returns:
        - None.
        """
        ...
