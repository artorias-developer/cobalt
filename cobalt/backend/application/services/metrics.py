#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime, timezone, timedelta
from typing import List, Dict

from psutil import disk_usage
from orjson import loads

from domain.exceptions import NotFoundError
from application.contracts.clients import AbstractCacheClient
from application.contracts.services import AbstractMetricsService
from application.contracts.mappers import AbstractMetricsServiceMapper
from application.contracts.clients import AbstractMetricsClient
from application.contracts.managers import AbstractConnectionsManager
from application.clients.containers.shared import ContainerConstants
from application.managers.connections.shared import RoomsConstants
from application.clients.caches.shared import CacheConstants
from application.dtos import (
    MetricDto,
    MetricDiskDto,
    MetricsSubscribeServerDto,
    MetricsUnsubscribeServerDto
)


class MetricsService(AbstractMetricsService):
    """
    Metrics from the metrics client, see :class:`AbstractMetricsService`.
    """
    cache_client: AbstractCacheClient
    metrics_client: AbstractMetricsClient
    metrics_mapper: AbstractMetricsServiceMapper
    connections_manager: AbstractConnectionsManager

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        metrics_client: AbstractMetricsClient,
        metrics_mapper: AbstractMetricsServiceMapper,
        connections_manager: AbstractConnectionsManager
    ):
        self.cache_client = cache_client
        self.metrics_client = metrics_client
        self.metrics_mapper = metrics_mapper
        self.connections_manager = connections_manager

    @staticmethod
    def _get_container_names(
        server_ids: List[int]
    ) -> List[str]:
        """
        Returns a list of container names for the given server IDs.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - List: List of container names.
        """
        return [
            ContainerConstants.SERVER_RUNTIME_KEY.format(
                server_id=server_id
            )
            for server_id in server_ids
        ]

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
        if not refresh:
            cached = await self.cache_client.get(
                key=CacheConstants.METRICS_HOST_DISK_KEY
            )

            if cached:
                data = loads(cached)
                return MetricDiskDto.from_dict(data)

        disk_data = disk_usage('/')
        now = datetime.now(timezone.utc)

        data = MetricDiskDto(
            free=disk_data.free,
            total=disk_data.total,
            last_check=now,
            next_check=now + timedelta(minutes=5)
        )

        await self.cache_client.set(
            key=CacheConstants.METRICS_HOST_DISK_KEY,
            value=data.model_dump_json(),
            expire=CacheConstants.EXPIRATION_5_MINUTES
        )

        return data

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
        metric = await self.metrics_client.host_last_cpu()

        if not metric:
            raise NotFoundError("Host CPU metrics not found")

        return self.metrics_mapper.dataclass_to_dto(
            dataclass=metric
        )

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
        metric = await self.metrics_client.host_last_ram()

        if not metric:
            raise NotFoundError("Host RAM metrics not found")

        return self.metrics_mapper.dataclass_to_dto(
            dataclass=metric
        )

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
        metrics = await self.metrics_client.host_all_cpu()

        if not metrics:
            raise NotFoundError("Host CPU metrics not found")

        return self.metrics_mapper.dataclasses_to_dtos(
            dataclasses=metrics
        )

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
        metrics = await self.metrics_client.host_all_ram()

        if not metrics:
            raise NotFoundError("Host RAM metrics not found")

        return self.metrics_mapper.dataclasses_to_dtos(
            dataclasses=metrics
        )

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
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        metric = await self.metrics_client.container_last_cpu(
            container=container_name
        )

        if not metric:
            raise NotFoundError("CPU metrics for server {server_id} not found", server_id=server_id)

        return self.metrics_mapper.dataclass_to_dto(
            dataclass=metric
        )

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
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        metric = await self.metrics_client.container_last_ram(
            container=container_name
        )

        if not metric:
            raise NotFoundError("RAM metrics for server {server_id} not found", server_id=server_id)

        return self.metrics_mapper.dataclass_to_dto(
            dataclass=metric
        )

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
        container_names = self._get_container_names(
            server_ids=server_ids
        )

        metrics = await self.metrics_client.containers_last_cpu(
            containers=container_names
        )

        if not metrics:
            raise NotFoundError("Servers CPU metrics not found")

        return {
            name: self.metrics_mapper.dataclass_to_dto(
                dataclass=entity
            )
            for name, entity in metrics.items()
        }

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
        container_names = self._get_container_names(
            server_ids=server_ids
        )

        metrics = await self.metrics_client.containers_last_ram(
            containers=container_names
        )

        if not metrics:
            raise NotFoundError("Servers RAM metrics not found")

        return {
            name: self.metrics_mapper.dataclass_to_dto(
                dataclass=entity
            )
            for name, entity in metrics.items()
        }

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
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        metrics = await self.metrics_client.container_all_cpu(
            container=container_name
        )

        if not metrics:
            raise NotFoundError("CPU metrics for server {server_id} not found", server_id=server_id)

        return self.metrics_mapper.dataclasses_to_dtos(
            dataclasses=metrics
        )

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
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        metrics = await self.metrics_client.container_all_ram(
            container=container_name
        )

        if not metrics:
            raise NotFoundError("RAM metrics for server {server_id} not found", server_id=server_id)

        return self.metrics_mapper.dataclasses_to_dtos(
            dataclasses=metrics
        )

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
        await self.connections_manager.join_room(
            connection_id=connection_id,
            room_name=RoomsConstants.HOST_CPU_METRICS_KEY,
            metadata={
                "type": "metrics_cpu",
                "target": "host"
            }
        )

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
        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=RoomsConstants.HOST_CPU_METRICS_KEY
        )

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
        await self.connections_manager.join_room(
            connection_id=connection_id,
            room_name=RoomsConstants.HOST_RAM_METRICS_KEY,
            metadata={
                "type": "metrics_ram",
                "target": "host"
            }
        )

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
        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=RoomsConstants.HOST_RAM_METRICS_KEY
        )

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
        room_name = RoomsConstants.SERVER_CPU_METRICS_KEY.format(
            server_id=dto.server_id
        )

        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=dto.server_id
        )

        await self.connections_manager.join_room(
            connection_id=connection_id,
            room_name=room_name,
            metadata={
                "type": "metrics_cpu",
                "target": "server",
                "server_id": dto.server_id,
                "container_name": container_name
            }
        )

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
        room_name = RoomsConstants.SERVER_CPU_METRICS_KEY.format(
            server_id=dto.server_id
        )

        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=room_name
        )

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
        room_name = RoomsConstants.SERVER_RAM_METRICS_KEY.format(
            server_id=dto.server_id
        )

        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=dto.server_id
        )

        await self.connections_manager.join_room(
            connection_id=connection_id,
            room_name=room_name,
            metadata={
                "type": "metrics_ram",
                "target": "server",
                "server_id": dto.server_id,
                "container_name": container_name
            }
        )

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
        room_name = RoomsConstants.SERVER_RAM_METRICS_KEY.format(
            server_id=dto.server_id
        )

        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=room_name
        )
