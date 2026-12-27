#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, List, Dict

from application.clients.metrics.shared import MetricPoint


class AbstractMetricsClient(ABC):
    """
    Client that reads the load of the host and the containers. Implemented by :class:`PrometheusClient`.
    """

    @abstractmethod
    async def initialize(self) -> None:
        """
        Prepare the client for use and open the underlying connection to the metrics server. Should be called on
        application startup if the client isn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def close(self) -> None:
        """
        Close the underlying connection to the metrics server and free all resources. Should be called on application
        shutdown if the client wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def host_last_cpu(self) -> Optional[MetricPoint]:
        """
        Gets the latest CPU load of the host.

        Parameters:
        - None.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def host_last_ram(self) -> Optional[MetricPoint]:
        """
        Gets the latest memory usage of the host.

        Parameters:
        - None.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def host_all_cpu(self) -> List[MetricPoint]:
        """
        Gets the history of the CPU load of the host for the chart.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        ...

    @abstractmethod
    async def host_all_ram(self) -> List[MetricPoint]:
        """
        Gets the history of the memory usage of the host for the chart.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        ...

    @abstractmethod
    async def container_last_cpu(
        self,
        container: str
    ) -> Optional[MetricPoint]:
        """
        Gets the latest CPU load of a container.

        Parameters:
        - container: Name of the container.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def container_last_ram(
        self,
        container: str
    ) -> Optional[MetricPoint]:
        """
        Gets the latest memory usage of a container.

        Parameters:
        - container: Name of the container.

        Returns:
        - MetricPoint: :class:`MetricPoint` with the latest value, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def container_all_cpu(
        self,
        container: str
    ) -> List[MetricPoint]:
        """
        Gets the history of the CPU load of a container for the chart.

        Parameters:
        - container: Name of the container.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        ...

    @abstractmethod
    async def container_all_ram(
        self,
        container: str
    ) -> List[MetricPoint]:
        """
        Gets the history of the memory usage of a container for the chart.

        Parameters:
        - container: Name of the container.

        Returns:
        - List: :class:`MetricPoint` objects, from old to new.
        """
        ...

    @abstractmethod
    async def containers_last_cpu(
        self,
        containers: List[str]
    ) -> Dict[str, MetricPoint]:
        """
        Gets the latest CPU load of several containers with one query.

        Parameters:
        - containers: List of container names.

        Returns:
        - Dict: Dictionary mapping container name to :class:`MetricPoint`.
        """
        ...

    @abstractmethod
    async def containers_last_ram(
        self,
        containers: List[str]
    ) -> Dict[str, MetricPoint]:
        """
        Gets the latest memory usage of several containers with one query.

        Parameters:
        - containers: List of container names.

        Returns:
        - Dict: Dictionary mapping container name to :class:`MetricPoint`.
        """
        ...