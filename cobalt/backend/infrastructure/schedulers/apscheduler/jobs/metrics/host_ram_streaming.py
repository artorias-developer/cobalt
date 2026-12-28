#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.dtos import MetricDto
from application.managers.connections.shared import RoomsConstants
from application.managers.events.shared import MetricEventEnum

from .base import BaseHostMetricsStreamingJob


class HostRamMetricsStreamingJob(BaseHostMetricsStreamingJob):
    """
    Sends the current memory usage of the host to the subscribed connections.
    """
    _ROOM_NAME = RoomsConstants.HOST_RAM_METRICS_KEY
    _EVENT = MetricEventEnum.HOST_RAM_METRIC

    async def _get_metric(self) -> MetricDto:
        """
        Reads the last memory usage of the host.

        Parameters:
        - None.

        Returns:
        - MetricDto: Last metric.

        Raises:
        - NotFoundError: If there is no metric yet.
        """
        return await self.metrics_service.host_last_ram()
