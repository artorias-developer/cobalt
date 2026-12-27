#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime, timezone
from typing import Any, List
from unittest.mock import AsyncMock, create_autospec

import pytest

from application.contracts.clients import AbstractHttpClient
from application.contracts.loggers import AbstractLogger
from infrastructure.clients.metrics.prometheus import PrometheusClient


def make_response(result: List[Any]) -> dict:
    return {"status": "success", "data": {"result": result}}


@pytest.fixture
def http_client() -> AsyncMock:
    return create_autospec(AbstractHttpClient, instance=True)


@pytest.fixture
def logger() -> AsyncMock:
    return create_autospec(AbstractLogger, instance=True)


@pytest.fixture
def client(http_client, logger) -> PrometheusClient:
    return PrometheusClient(
        base_url="http://prometheus:9090/",
        http_client=http_client,
        logger=logger
    )


LAST_VALUE_METHODS = [
    ("host_last_cpu", {}),
    ("host_last_ram", {}),
    ("container_last_cpu", {"container": "server_1"}),
    ("container_last_ram", {"container": "server_1"})
]
HISTORY_METHODS = [
    ("host_all_cpu", {}),
    ("host_all_ram", {}),
    ("container_all_cpu", {"container": "server_1"}),
    ("container_all_ram", {"container": "server_1"})
]
SEVERAL_CONTAINERS_METHODS = ["containers_last_cpu", "containers_last_ram"]


class TestLastValue:
    @pytest.mark.parametrize("method, arguments", LAST_VALUE_METHODS)
    async def test_returns_rounded_value(self, client, http_client, method, arguments):
        http_client.request.return_value = make_response([{"metric": {}, "value": [1700000000, "12.3456"]}])

        point = await getattr(client, method)(**arguments)

        assert point.value == 12.35
        assert point.date.tzinfo is timezone.utc
        assert http_client.request.await_args.kwargs["url"] == "http://prometheus:9090/api/v1/query"

    @pytest.mark.parametrize("method, arguments", LAST_VALUE_METHODS)
    @pytest.mark.parametrize("response", [None, {}, make_response([])])
    async def test_returns_none_without_data(self, client, http_client, method, arguments, response):
        http_client.request.return_value = response

        assert await getattr(client, method)(**arguments) is None

    async def test_zero_is_a_value(self, client, http_client):
        http_client.request.return_value = make_response([{"metric": {}, "value": [1700000000, "0"]}])

        assert (await client.host_last_cpu()).value == 0

    async def test_unexpected_format_is_logged(self, client, http_client, logger):
        http_client.request.return_value = make_response([{"metric": {}}])

        assert await client.host_last_cpu() is None
        logger.exception.assert_called_once()

    @pytest.mark.parametrize("method", ["container_last_cpu", "container_last_ram"])
    async def test_query_selects_the_container(self, client, http_client, method):
        http_client.request.return_value = None

        await getattr(client, method)(container="server_7")

        assert 'name="server_7"' in http_client.request.await_args.kwargs["params"]["query"]


class TestHistory:
    @pytest.mark.parametrize("method, arguments", HISTORY_METHODS)
    async def test_returns_points_from_old_to_new(self, client, http_client, method, arguments):
        http_client.request.return_value = make_response([
            {"metric": {}, "values": [[1700000006, "3"], [1700000003, "2.555"]]},
            {"metric": {}, "values": [[1700000000, "1"]]}
        ])

        points = await getattr(client, method)(**arguments)

        assert [point.date for point in points] == [
            datetime.fromtimestamp(timestamp, tz=timezone.utc)
            for timestamp in (1700000000, 1700000003, 1700000006)
        ]
        assert [point.value for point in points] == [1, round(2.555, 2), 3]

    @pytest.mark.parametrize("method, arguments", HISTORY_METHODS)
    @pytest.mark.parametrize("response", [None, {}, make_response([])])
    async def test_returns_empty_list_without_data(self, client, http_client, method, arguments, response):
        http_client.request.return_value = response

        assert await getattr(client, method)(**arguments) == []

    async def test_requests_the_last_15_minutes(self, client, http_client):
        http_client.request.return_value = None

        await client.host_all_cpu()

        request = http_client.request.await_args.kwargs
        assert request["url"] == "http://prometheus:9090/api/v1/query_range"
        assert request["params"]["step"] == "3s"
        # One step less, so the range has exactly as many points as fit into 15 minutes.
        assert request["params"]["end"] - request["params"]["start"] == pytest.approx(15 * 60 - 3)


class TestSeveralContainers:
    @pytest.mark.parametrize("method", SEVERAL_CONTAINERS_METHODS)
    async def test_uses_one_query_and_fills_missing_with_zero(self, client, http_client, method):
        http_client.request.return_value = make_response([
            {"metric": {"name": "server_1"}, "value": [1700000000, "10.126"]},
            {"metric": {}, "value": [1700000000, "99"]}
        ])

        points = await getattr(client, method)(containers=["server_1", "server_2"])

        assert {name: point.value for name, point in points.items()} == {"server_1": 10.13, "server_2": 0}
        http_client.request.assert_awaited_once()
        assert 'name=~"server_1|server_2"' in http_client.request.await_args.kwargs["params"]["query"]

    @pytest.mark.parametrize("method", SEVERAL_CONTAINERS_METHODS)
    async def test_no_containers_make_no_request(self, client, http_client, method):
        assert await getattr(client, method)(containers=[]) == {}
        http_client.request.assert_not_awaited()

    async def test_unexpected_format_is_logged(self, client, http_client, logger):
        http_client.request.return_value = make_response([{"metric": {"name": "server_1"}}])

        points = await client.containers_last_cpu(containers=["server_1"])

        assert points["server_1"].value == 0
        logger.exception.assert_called_once()


class TestLifecycle:
    async def test_opens_and_closes_the_http_client(self, client, http_client):
        await client.initialize()
        await client.close()

        http_client.initialize.assert_awaited_once()
        http_client.close.assert_awaited_once()
