#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpMetricsRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the metrics. Implemented by :class:`HttpMetricsRouter`.
    """

    @abstractmethod
    async def host_disk(
        self,
        refresh: bool = False
    ) -> Any:
        """
        Gets the disk space of the host. It is cached until the next check.

        Parameters:
        - refresh: True to check the disk now and not use the cached value.

        Returns:
        - Any: Response of the endpoint.
        """
        ...

    @abstractmethod
    async def host_last_cpu(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the latest CPU load of the host.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def host_last_ram(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the latest memory usage of the host.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def host_all_cpu(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the history of the CPU load of the host for the chart.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def host_all_ram(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the history of the memory usage of the host for the chart.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_last_cpu(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the latest CPU load of a server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_last_ram(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the latest memory usage of a server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_all_cpu(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the history of the CPU load of a server for the chart.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    @abstractmethod
    async def server_all_ram(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the history of the memory usage of a server for the chart.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...