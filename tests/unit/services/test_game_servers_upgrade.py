#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Upgrade flow of the game servers base service: what happens to a running server when the upgrade
fails or is canceled, and what happens to the server files Cobalt manages.
"""

from asyncio import CancelledError, Event, create_task
from importlib import import_module
from os import environ
from pathlib import Path
from shutil import copytree
from signal import SIGTERM
from subprocess import PIPE, Popen
from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, call

import pytest

from domain.enums import EnvironmentEnum, ServerStateEnum
from domain.exceptions import UnexpectedError
from application.contracts import games as contracts_games
from application.contracts.games import AbstractServersService
from application.dtos import ServerUpdateDto


RUNTIME = "cobalt_server_1"
BACKEND_DIR = Path(contracts_games.__file__).parents[3]
UPGRADERS = sorted((BACKEND_DIR / "games").glob("*/*/build/scripts/upgrader.sh"))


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


async def test_upgrader_container_never_restarts(service, containers_client):
    containers_client.container_wait.return_value = {"StatusCode": 0}

    await service._create_upgrader_container(server_id=1, version="1.2.0")

    assert containers_client.container_create.await_args.kwargs["restart_policy"] == "no"


def _written_versions(core_servers_service) -> list:
    return [update.kwargs["dto"].version for update in core_servers_service.update_one.await_args_list]


class TestVersion:
    async def test_new_version_is_written_only_after_success(self, service, containers_client, core_servers_service):
        containers_client.container_wait.return_value = {"StatusCode": 0}

        await service._create_upgrader_container(server_id=1, version="1.2.0")

        assert [update.kwargs["dto"] for update in core_servers_service.update_one.await_args_list] == [
            ServerUpdateDto(state=ServerStateEnum.UPGRADING),
            ServerUpdateDto(state=ServerStateEnum.INSTALLED, version="1.2.0")
        ]

    async def test_failed_upgrade_keeps_old_version(self, service, containers_client, core_servers_service):
        containers_client.container_wait.return_value = {"StatusCode": 1}

        with pytest.raises(Exception):
            await service._create_upgrader_container(server_id=1, version="1.2.0")

        assert _written_versions(core_servers_service) == [None, None]

    async def test_canceled_upgrade_keeps_old_version(self, service, containers_client, core_servers_service):
        async def container_wait(**_):
            core_servers_service.get_one_by_id.return_value = SimpleNamespace(state=ServerStateEnum.UPGRADE_CANCELED)
            return {"StatusCode": 0}

        containers_client.container_wait.side_effect = container_wait

        await service._create_upgrader_container(server_id=1, version="1.2.0")

        assert _written_versions(core_servers_service) == [None]


def _game_services() -> list:
    services = []

    for file in sorted((BACKEND_DIR / "games").glob("*/*/application/services/servers.py")):
        module = import_module(".".join(file.relative_to(BACKEND_DIR).with_suffix("").parts))
        services += [
            item for item in vars(module).values()
            if isinstance(item, type) and issubclass(item, AbstractServersService) and item.__module__ == module.__name__
        ]

    return services


class TestIsUpgradeSupported:
    @pytest.mark.parametrize("game_service", _game_services(), ids=lambda item: item.__module__)
    async def test_flag_matches_implementation(self, game_service, containers_client, logger):
        game_server = MagicMock(spec=game_service, _STEAM_APP_ID=1, logger=logger)
        game_server._create_upgrader_container = AsyncMock()

        await game_service.upgrade(game_server, server_id=1, version="1.2.0", download_link=None)

        assert game_service.is_upgrade_supported is bool(game_server._create_upgrader_container.await_count)

    def test_games_are_found(self):
        assert len(_game_services()) == 11


class TestUpgraderStop:
    async def test_started_upgrader_is_stopped_before_removal(self, service, containers_client):
        await service._create_upgrader_container(server_id=1, version="1.2.0")

        calls = [
            method for method, _, arguments in containers_client.method_calls
            if arguments.get("container_name") == f"{RUNTIME}_upgrader"
        ]

        assert calls[-2:] == ["container_stop", "container_remove"]

    async def test_cancel_stops_upgrader_before_removal(self, service, containers_client):
        containers_client.container_stop.side_effect = UnexpectedError("docker is down")

        await service.cancel(server_id=1, state=ServerStateEnum.UPGRADE_CANCELED)

        calls = [method for method, _, _ in containers_client.method_calls]

        assert calls.index("container_stop") < calls.index("container_remove")


class _Upgrader:
    """
    Runs an upgrader script with a fake SteamCMD that replaces every file Cobalt manages.
    """
    def __init__(self, script: Path, directory: Path):
        self.script = script
        self.root = directory / "root"
        self.started = directory / "started"
        self.programs = directory / "bin"
        self.installation = directory / "installation"

        data = script.parents[1] / "data"
        self.files = [str(file.relative_to(data)) for file in data.rglob("*") if file.is_file()]

        copytree(data, self.installation / "server_files")
        self.programs.mkdir()
        self._write_program("sleep", "exit 0")

        for file in self.files:
            path = self.root / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("mine")

    def _write_program(self, name: str, body: str) -> None:
        program = self.programs / name
        program.write_text(f"#!/bin/bash\n{body}\n")
        program.chmod(0o755)

    def start(self, result: str) -> Popen:
        replace_files = "\n".join(f'echo original > "$SERVER_ROOT/{file}"' for file in self.files)
        self._write_program("steamcmd.sh", f'{replace_files}\ntouch "{self.started}"\n{result}')

        return Popen(
            ["bash", str(self.script)],
            env={
                **environ,
                "PATH": f"{self.programs}:{environ['PATH']}",
                "SERVER_ROOT": str(self.root),
                "INSTALLATION_DIR": str(self.installation),
                "APP_ID": "1"
            },
            stdout=PIPE,
            stderr=PIPE,
            start_new_session=True
        )

    def assert_files_kept(self) -> None:
        assert {(self.root / file).read_text() for file in self.files} == {"mine"}
        assert not list(self.root.glob(".upgrade_backup*"))


@pytest.mark.parametrize("script", UPGRADERS, ids=lambda item: item.parents[3].name)
class TestUpgraderScripts:
    @pytest.mark.parametrize(
        ("result", "exit_code"),
        [("echo \"Success! App '1' fully installed.\"", 0), ("echo failed", 1)],
        ids=["success", "failure"]
    )
    def test_server_files_are_kept(self, script, tmp_path, result, exit_code):
        upgrader = _Upgrader(script, tmp_path)

        process = upgrader.start(result)
        _, errors = process.communicate(timeout=20)

        assert process.returncode == exit_code, errors
        upgrader.assert_files_kept()

    def test_stopped_upgrade_puts_files_back(self, script, tmp_path):
        upgrader = _Upgrader(script, tmp_path)
        process = upgrader.start("exec /bin/sleep 30")
        deadline = monotonic() + 10

        while not upgrader.started.exists() and monotonic() < deadline:
            sleep(0.01)

        process.send_signal(SIGTERM)
        process.communicate(timeout=10)

        assert process.returncode == 1
        upgrader.assert_files_kept()

    def test_files_of_killed_upgrade_are_put_back_by_the_next_one(self, script, tmp_path):
        upgrader = _Upgrader(script, tmp_path)

        for file in upgrader.files:
            backup = upgrader.root / ".upgrade_backup" / file
            backup.parent.mkdir(parents=True, exist_ok=True)
            backup.write_text("mine")
            (upgrader.root / file).write_text("original")

        upgrader.start("echo \"Success! App '1' fully installed.\"").communicate(timeout=20)

        upgrader.assert_files_kept()

    def test_deleted_file_is_not_created(self, script, tmp_path):
        upgrader = _Upgrader(script, tmp_path)
        (upgrader.root / upgrader.files[0]).unlink()

        upgrader.start("echo failed").communicate(timeout=20)

        assert (upgrader.root / upgrader.files[0]).read_text() == "original\n"

    def test_image_lists_every_managed_file(self, script, tmp_path):
        container_file = (script.parents[1] / "Container.upgrader").read_text()

        assert "COPY data/ server_files/\n" in container_file
        assert "scripts/runtime.sh server_files/\n" in container_file


def test_upgraders_are_found():
    assert len(UPGRADERS) == 4
