#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.dtos import MetricDto
from application.managers.connections.shared import RoomsConstants
from application.managers.events.shared import MetricEventEnum

from .base import BaseHostMetricsStreamingJob


class HostCpuMetricsStreamingJob(BaseHostMetricsStreamingJob):
    """
    Sends the current CPU load of the host to the subscribed connections.
    """
    _ROOM_NAME = RoomsConstants.HOST_CPU_METRICS_KEY
    _EVENT = MetricEventEnum.HOST_CPU_METRIC

    async def _get_metric(self) -> MetricDto:
        """
        Reads the last CPU load of the host.

        Parameters:
        - None.

        Returns:
        - MetricDto: Last metric.

        Raises:
        - NotFoundError: If there is no metric yet.
        """
        return await self.metrics_service.host_last_cpu()
