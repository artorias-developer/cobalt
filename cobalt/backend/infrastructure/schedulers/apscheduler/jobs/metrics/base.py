#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod
from typing import ClassVar, Dict, List

from domain.exceptions import NotFoundError
from application.contracts.services import AbstractMetricsService
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.loggers import AbstractLogger
from application.dtos import MetricDto
from application.managers.events.shared import MetricEventEnum
from application.shared import gather_in_batches
from infrastructure.schedulers.apscheduler.jobs.base import BaseApschedulerJob


class BaseMetricsStreamingJob(BaseApschedulerJob):
    """
    Base of the jobs that send the current metrics to the subscribed connections.
    """
    _EVENT: ClassVar[MetricEventEnum]

    metrics_service: AbstractMetricsService
    connections_manager: AbstractConnectionsManager

    def __init__(
        self,
        metrics_service: AbstractMetricsService,
        connections_manager: AbstractConnectionsManager,
        logger: AbstractLogger
    ):
        super().__init__(logger)

        self.metrics_service = metrics_service
        self.connections_manager = connections_manager


class BaseHostMetricsStreamingJob(BaseMetricsStreamingJob):
    """
    Base of the jobs that send one metric of the host. A job only names its room and event and reads the metric.
    """
    _ROOM_NAME: ClassVar[str]

    @abstractmethod
    async def _get_metric(self) -> MetricDto:
        """
        Reads the last metric.

        Parameters:
        - None.

        Returns:
        - MetricDto: Last metric.

        Raises:
        - NotFoundError: If there is no metric yet.
        """
        ...

    async def execute(self) -> None:
        """
        Sends the last metric to all subscribers.

        Does nothing when the room has no subscribers, so the metrics source is not queried in vain.

        Parameters:
        - None.

        Returns:
        - None.
        """
        has_subscribers = await self.connections_manager.has_connections(
            room_name=self._ROOM_NAME
        )

        if not has_subscribers:
            return

        try:
            metric = await self._get_metric()
        except NotFoundError:
            return

        await self.connections_manager.send_to_room(
            room_name=self._ROOM_NAME,
            data={
                "type": "message",
                "event": self._EVENT,
                "data": metric.model_dump(mode="json")
            }
        )


class BaseServersMetricsStreamingJob(BaseMetricsStreamingJob):
    """
    Base of the jobs that send one metric of every watched server. A job only names the type of its rooms and its event
    and reads the metrics.
    """
    _ROOM_TYPE: ClassVar[str]

    @abstractmethod
    async def _get_metrics(
        self,
        server_ids: List[int]
    ) -> Dict[str, MetricDto]:
        """
        Reads the last metric of the servers with one request.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - Dict: Last metrics by container name.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        ...

    async def execute(self) -> None:
        """
        Sends the last metric of every server to the subscribers of this server.

        Does nothing when no server is watched, so the metrics source is not queried in vain.

        Parameters:
        - None.

        Returns:
        - None.
        """
        rooms = await self.connections_manager.find_rooms_by_metadata(
            type=self._ROOM_TYPE,
            target="server"
        )

        watched_rooms = {
            room.metadata["container_name"]: (room_name, room.metadata["server_id"])
            for room_name, room in rooms
            if room.connections
        }

        if not watched_rooms:
            return

        try:
            metrics = await self._get_metrics(
                server_ids=[server_id for _, server_id in watched_rooms.values()]
            )
        except NotFoundError:
            return

        await gather_in_batches(
            awaitables=[
                self.connections_manager.send_to_room(
                    room_name=watched_rooms[container_name][0],
                    data={
                        "type": "message",
                        "event": self._EVENT,
                        "server_id": watched_rooms[container_name][1],
                        "data": metric.model_dump(mode="json")
                    }
                )
                for container_name, metric in metrics.items()
                if container_name in watched_rooms
            ]
        )
