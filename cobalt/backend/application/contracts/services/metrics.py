#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import List, Dict

from application.dtos import (
    MetricDto,
    MetricDiskDto,
    MetricsSubscribeServerDto,
    MetricsUnsubscribeServerDto
)


class AbstractMetricsService(ABC):
    """
    Load of the host and of the game servers: the history and the live values. Implemented by :class:`MetricsService`.
    """

    @abstractmethod
    async def host_disk(
        self,
        refresh: bool = False
    ) -> MetricDiskDto:
        """
        Gets the disk space of the host. It is cached until the next check.

        Parameters:
        - refresh: True to check the disk now and not use the cached value.

        Returns:
        - MetricDiskDto: :class:`MetricDiskDto`.
        """
        ...

    @abstractmethod
    async def host_last_cpu(self) -> MetricDto:
        """
        Gets the latest CPU load of the host.

        Parameters:
        - None.

        Returns:
        - MetricDto: :class:`MetricDto` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def host_last_ram(self) -> MetricDto:
        """
        Gets the latest memory usage of the host.

        Parameters:
        - None.

        Returns:
        - MetricDto: :class:`MetricDto` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def host_all_cpu(self) -> List[MetricDto]:
        """
        Gets the history of the CPU load of the host for the chart.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricDto` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def host_all_ram(self) -> List[MetricDto]:
        """
        Gets the history of the memory usage of the host for the chart.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricDto` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_last_cpu(
        self,
        server_id: int
    ) -> MetricDto:
        """
        Gets the latest CPU load of a server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - MetricDto: :class:`MetricDto` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_last_ram(
        self,
        server_id: int
    ) -> MetricDto:
        """
        Gets the latest memory usage of a server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - MetricDto: :class:`MetricDto` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def servers_last_cpu(
        self,
        server_ids: List[int]
    ) -> Dict[str, MetricDto]:
        """
        Gets the latest CPU load of several servers with one query.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - Dict: Dictionary mapping container name to :class:`MetricDto`.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def servers_last_ram(
        self,
        server_ids: List[int]
    ) -> Dict[str, MetricDto]:
        """
        Gets the latest memory usage of several servers with one query.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - Dict: Dictionary mapping container name to :class:`MetricDto`.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_all_cpu(
        self,
        server_id: int
    ) -> List[MetricDto]:
        """
        Gets the history of the CPU load of a server for the chart.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - List: :class:`MetricDto` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_all_ram(
        self,
        server_id: int
    ) -> List[MetricDto]:
        """
        Gets the history of the memory usage of a server for the chart.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - List: :class:`MetricDto` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def subscribe_host_cpu(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the CPU load of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_host_cpu(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the CPU load of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_host_ram(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the memory usage of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_host_ram(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the memory usage of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_server_cpu(
        self,
        connection_id: int,
        dto: MetricsSubscribeServerDto
    ) -> None:
        """
        Starts sending the CPU load of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsSubscribeServerDto`.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_server_cpu(
        self,
        connection_id: int,
        dto: MetricsUnsubscribeServerDto
    ) -> None:
        """
        Stops sending the CPU load of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsUnsubscribeServerDto`.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def subscribe_server_ram(
        self,
        connection_id: int,
        dto: MetricsSubscribeServerDto
    ) -> None:
        """
        Starts sending the memory usage of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsSubscribeServerDto`.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_server_ram(
        self,
        connection_id: int,
        dto: MetricsUnsubscribeServerDto
    ) -> None:
        """
        Stops sending the memory usage of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsUnsubscribeServerDto`.

        Returns:
        - None.
        """
        ...
