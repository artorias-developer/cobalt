#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Dict, List

from application.dtos import MetricDto
from application.managers.events.shared import MetricEventEnum

from .base import BaseServersMetricsStreamingJob


class ServersRamMetricsStreamingJob(BaseServersMetricsStreamingJob):
    """
    Sends the current memory usage of the servers to the subscribed connections.
    """
    _ROOM_TYPE = "metrics_ram"
    _EVENT = MetricEventEnum.SERVER_RAM_METRIC

    async def _get_metrics(
        self,
        server_ids: List[int]
    ) -> Dict[str, MetricDto]:
        """
        Reads the last memory usage of the servers with one request.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - Dict: Last metrics by container name.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        return await self.metrics_service.servers_last_ram(
            server_ids=server_ids
        )
