#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

import pytest

from domain.exceptions import NotFoundError
from application.managers.connections.shared import Room
from application.managers.events.shared import MetricEventEnum
from infrastructure.schedulers.apscheduler.jobs import (
    HostCpuMetricsStreamingJob,
    HostRamMetricsStreamingJob,
    ServersCpuMetricsStreamingJob,
    ServersRamMetricsStreamingJob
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


SERVERS_JOBS = [
    (ServersCpuMetricsStreamingJob, "servers_last_cpu", "metrics_cpu", MetricEventEnum.SERVER_CPU_METRIC),
    (ServersRamMetricsStreamingJob, "servers_last_ram", "metrics_ram", MetricEventEnum.SERVER_RAM_METRIC)
]


@pytest.mark.parametrize("job_class, metric_method, room_type, event", SERVERS_JOBS)
class TestServersMetricsStreaming:
    @pytest.fixture
    def job(self, job_class, metrics_service_mock, connections_manager, logger):
        return job_class(
            metrics_service=metrics_service_mock,
            connections_manager=connections_manager,
            logger=logger
        )

    async def test_does_not_query_metrics_without_rooms(
        self, job, metrics_service_mock, connections_manager, metric_method, room_type, event
    ):
        connections_manager.find_rooms_by_metadata.return_value = []

        await job.execute()

        connections_manager.find_rooms_by_metadata.assert_awaited_once_with(type=room_type, target="server")
        getattr(metrics_service_mock, metric_method).assert_not_awaited()

    async def test_every_room_gets_the_metric_of_its_server(
        self, job, metrics_service_mock, connections_manager, metric_method, room_type, event
    ):
        connections_manager.find_rooms_by_metadata.return_value = [
            (f"room:{server_id}", Room(
                connections={server_id},
                metadata={"server_id": server_id, "container_name": f"cobalt_server_{server_id}"}
            ))
            for server_id in (1, 2)
        ]
        metric = make_metric_dto()
        getattr(metrics_service_mock, metric_method).return_value = {
            "cobalt_server_2": metric,
            "cobalt_server_9": metric
        }

        await job.execute()

        getattr(metrics_service_mock, metric_method).assert_awaited_once_with(server_ids=[1, 2])
        connections_manager.send_to_room.assert_awaited_once_with(
            room_name="room:2",
            data={
                "type": "message",
                "event": event,
                "server_id": 2,
                "data": metric.model_dump(mode="json")
            }
        )
