#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Upgrade flow of the game servers base service: what happens to a running server when the upgrade
fails or is canceled.
"""

from asyncio import CancelledError, Event, create_task
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, call

import pytest

from domain.enums import EnvironmentEnum, ServerStateEnum
from domain.exceptions import UnexpectedError
from application.contracts.games import AbstractServersService
from application.dtos import ServerUpdateDto


RUNTIME = "cobalt_server_1"


class _ServersService(AbstractServersService):
    async def create(self, server_id, version, download_link) -> None:
        ...

    async def upgrade(self, server_id, version, download_link) -> None:
        ...


@pytest.fixture
def core_servers_service() -> MagicMock:
    service = MagicMock()
    service.get_one_by_id = AsyncMock(return_value=SimpleNamespace(state=ServerStateEnum.UPGRADING))
    service.update_one = AsyncMock()
    return service


@pytest.fixture
def service(containers_client, connections_manager, logger, core_servers_service) -> _ServersService:
    containers_client.container_status.return_value = SimpleNamespace(running=True)

    return _ServersService(
        build_dir=Path("/build"),
        app_containers_dir=Path("/app/containers"),
        host_containers_dir=Path("/host/containers"),
        core_servers_service=core_servers_service,
        containers_client=containers_client,
        connections_manager=connections_manager,
        logger=logger,
        app_environment=EnvironmentEnum.DEVELOPMENT
    )


def _runtime_starts(containers_client) -> int:
    return containers_client.container_start.await_args_list.count(call(container_name=RUNTIME))


class TestInterruptedUpgrade:
    async def test_build_failure_starts_running_server_again(self, service, containers_client, core_servers_service):
        containers_client.image_build.side_effect = UnexpectedError("build failed")

        with pytest.raises(UnexpectedError):
            await service._create_upgrader_container(server_id=1, version="1.2.0")

        containers_client.container_stop.assert_awaited_once_with(container_name=RUNTIME)
        assert _runtime_starts(containers_client) == 1
        assert core_servers_service.update_one.await_args_list[-1].kwargs["dto"] == ServerUpdateDto(
            state=ServerStateEnum.UPGRADE_FAILED
        )

    async def test_stopped_server_is_not_started(self, service, containers_client):
        containers_client.container_status.return_value = SimpleNamespace(running=False)
        containers_client.image_build.side_effect = UnexpectedError("build failed")

        with pytest.raises(UnexpectedError):
            await service._create_upgrader_container(server_id=1, version="1.2.0")

        assert _runtime_starts(containers_client) == 0

    async def test_failure_after_upgrader_started_keeps_server_stopped(self, service, containers_client):
        containers_client.container_wait.return_value = {"StatusCode": 1}

        with pytest.raises(Exception):
            await service._create_upgrader_container(server_id=1, version="1.2.0")

        assert _runtime_starts(containers_client) == 0

    async def test_cancel_during_build_starts_running_server_again(self, service, containers_client):
        building = Event()

        async def image_build(**_):
            building.set()
            await Event().wait()

        containers_client.image_build.side_effect = image_build

        task = create_task(service._create_upgrader_container(server_id=1, version="1.2.0"))
        await building.wait()
        task.cancel()

        with pytest.raises(CancelledError):
            await task

        assert _runtime_starts(containers_client) == 1

    async def test_cancel_while_upgrader_runs_keeps_server_stopped(self, service, containers_client):
        waiting = Event()

        async def container_wait(**_):
            waiting.set()
            await Event().wait()

        containers_client.container_wait.side_effect = container_wait

        task = create_task(service._create_upgrader_container(server_id=1, version="1.2.0"))
        await waiting.wait()
        task.cancel()

        with pytest.raises(CancelledError):
            await task

        assert _runtime_starts(containers_client) == 0

    async def test_successful_upgrade_starts_server_once(self, service, containers_client):
        containers_client.container_wait.return_value = {"StatusCode": 0}

        await service._create_upgrader_container(server_id=1, version="1.2.0")

        assert _runtime_starts(containers_client) == 1
