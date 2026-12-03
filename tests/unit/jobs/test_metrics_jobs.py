#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

import pytest

from domain.exceptions import NotFoundError
from application.managers.events.shared import MetricEventEnum
from infrastructure.schedulers.apscheduler.jobs import (
    HostCpuMetricsStreamingJob,
    HostRamMetricsStreamingJob
)

from helpers.factories import make_metric_dto


HOST_JOBS = [
    (HostCpuMetricsStreamingJob, "host_last_cpu", "metrics:host:cpu", MetricEventEnum.HOST_CPU_METRIC),
    (HostRamMetricsStreamingJob, "host_last_ram", "metrics:host:ram", MetricEventEnum.HOST_RAM_METRIC)
]


@pytest.mark.parametrize("job_class, metric_method, room_name, event", HOST_JOBS)
class TestHostMetricsStreaming:
    @pytest.fixture
    def job(self, job_class, metrics_service_mock, connections_manager, logger):
        return job_class(
            metrics_service=metrics_service_mock,
            connections_manager=connections_manager,
            logger=logger
        )

    async def test_does_not_query_metrics_without_subscribers(
        self, job, metrics_service_mock, connections_manager, metric_method, room_name, event
    ):
        connections_manager.has_connections.return_value = False

        await job.execute()

        connections_manager.has_connections.assert_awaited_once_with(room_name=room_name)
        getattr(metrics_service_mock, metric_method).assert_not_awaited()
        connections_manager.send_to_room.assert_not_awaited()

    async def test_sends_last_metric_to_subscribers(
        self, job, metrics_service_mock, connections_manager, metric_method, room_name, event
    ):
        connections_manager.has_connections.return_value = True
        metric = make_metric_dto()
        getattr(metrics_service_mock, metric_method).return_value = metric

        await job.execute()

        connections_manager.send_to_room.assert_awaited_once_with(
            room_name=room_name,
            data={
                "type": "message",
                "event": event,
                "data": metric.model_dump(mode="json")
            }
        )

    async def test_missing_metric_sends_nothing(
        self, job, metrics_service_mock, connections_manager, metric_method, room_name, event
    ):
        connections_manager.has_connections.return_value = True
        getattr(metrics_service_mock, metric_method).side_effect = NotFoundError("No metrics")

        await job.execute()

        connections_manager.send_to_room.assert_not_awaited()
