#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Dict, List

from application.dtos import MetricDto
from application.managers.events.shared import MetricEventEnum

from .base import BaseServersMetricsStreamingJob


class ServersCpuMetricsStreamingJob(BaseServersMetricsStreamingJob):
    """
    Sends the current CPU load of the servers to the subscribed connections.
    """
    _ROOM_TYPE = "metrics_cpu"
    _EVENT = MetricEventEnum.SERVER_CPU_METRIC

    async def _get_metrics(
        self,
        server_ids: List[int]
    ) -> Dict[str, MetricDto]:
        """
        Reads the last CPU load of the servers with one request.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - Dict: Last metrics by container name.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        return await self.metrics_service.servers_last_cpu(
            server_ids=server_ids
        )
