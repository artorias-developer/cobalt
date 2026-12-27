#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from domain.exceptions import NotFoundError
from application.contracts.services import AbstractMetricsService
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.loggers import AbstractLogger
from application.managers.connections.shared import RoomsConstants
from application.managers.events.shared import MetricEventEnum
from infrastructure.schedulers.apscheduler.jobs import BaseApschedulerJob


class HostRamMetricsStreamingJob(BaseApschedulerJob):
    """
    Sends the current memory usage of the host to the subscribed connections.
    """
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

    async def execute(self) -> None:
        """
        Sends last host RAM metric to all subscribers.

        Does nothing when the room has no subscribers, so the metrics source is not queried in vain.

        Parameters:
        - None.

        Returns:
        - None.
        """
        has_subscribers = await self.connections_manager.has_connections(
            room_name=RoomsConstants.HOST_RAM_METRICS_KEY
        )

        if not has_subscribers:
            return

        try:
            metric = await self.metrics_service.host_last_ram()
        except NotFoundError:
            return

        metric_dict = metric.model_dump(mode="json")

        await self.connections_manager.send_to_room(
            room_name=RoomsConstants.HOST_RAM_METRICS_KEY,
            data={
                "type": "message",
                "event": MetricEventEnum.HOST_RAM_METRIC,
                "data": metric_dict
            }
        )