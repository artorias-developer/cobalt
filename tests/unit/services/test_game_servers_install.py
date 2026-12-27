#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Install and delete flow of the game servers: a failed installer must never look like an installed server and
a failed cleanup must never look like a deleted one.
"""

from os import environ
from pathlib import Path
from subprocess import CompletedProcess, run
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from domain.enums import EnvironmentEnum, ServerStateEnum
from domain.exceptions import NotFoundError, UnexpectedError
from application.contracts import games as contracts_games
from application.contracts.games import AbstractServersService


RUNTIME = "cobalt_server_1"
MARKER = "server.jar"
GAMES_DIR = Path(contracts_games.__file__).parents[3] / "games"
INSTALLERS = sorted(GAMES_DIR.glob("*/*/build/scripts/installer.sh"))


class _ServersService(AbstractServersService):
    async def create(self, server_id, version, download_link) -> None:
        ...

    async def upgrade(self, server_id, version, download_link) -> None:
        ...


@pytest.fixture
def core_servers_service() -> MagicMock:
    service = MagicMock()
    service.get_one_by_id = AsyncMock(return_value=SimpleNamespace(state=ServerStateEnum.INSTALLATION))
    service.update_one = AsyncMock()
    return service


@pytest.fixture
def service(containers_client, connections_manager, logger, core_servers_service, tmp_path) -> _ServersService:
    return _ServersService(
        build_dir=Path("/build"),
        app_containers_dir=tmp_path,
        host_containers_dir=Path("/host/containers"),
        core_servers_service=core_servers_service,
        containers_client=containers_client,
        connections_manager=connections_manager,
        logger=logger,
        app_environment=EnvironmentEnum.DEVELOPMENT
    )


def _finish_installer(containers_client, tmp_path, exit_code: int) -> None:
    async def container_wait(**_):
        (tmp_path / RUNTIME / MARKER).touch()
        return {"StatusCode": exit_code}

    containers_client.container_wait.side_effect = container_wait


def _written_states(core_servers_service) -> list:
    return [update.kwargs["dto"].state for update in core_servers_service.update_one.await_args_list]


class TestInstallerExitCode:
    async def test_failed_installer_with_marker_marks_server_failed(
        self, service, containers_client, core_servers_service, tmp_path
    ):
        _finish_installer(containers_client, tmp_path, exit_code=1)

        with pytest.raises(RuntimeError):
            await service._create_installer_container(server_id=1, installation_marker=MARKER)

        assert _written_states(core_servers_service)[-1] == ServerStateEnum.INSTALL_FAILED
        assert not (tmp_path / RUNTIME).exists()

    async def test_successful_installer_keeps_files(self, service, containers_client, core_servers_service, tmp_path):
        _finish_installer(containers_client, tmp_path, exit_code=0)

        await service._create_installer_container(server_id=1, installation_marker=MARKER)

        assert ServerStateEnum.INSTALL_FAILED not in _written_states(core_servers_service)
        assert (tmp_path / RUNTIME / MARKER).exists()

    async def test_installer_container_never_restarts(self, service, containers_client, tmp_path):
        _finish_installer(containers_client, tmp_path, exit_code=0)

        await service._create_installer_container(server_id=1, installation_marker=MARKER)

        assert containers_client.container_create.await_args.kwargs["restart_policy"] == "no"


class TestDelete:
    async def test_removes_containers_and_files(self, service, containers_client, tmp_path):
        (tmp_path / RUNTIME).mkdir()

        await service.delete(server_id=1)

        assert containers_client.container_remove.await_count == 3
        assert not (tmp_path / RUNTIME).exists()

    async def test_missing_containers_are_not_an_error(self, service, containers_client):
        containers_client.container_remove.side_effect = NotFoundError("Container not found")

        await service.delete(server_id=1)

    async def test_failed_container_removal_keeps_files(self, service, containers_client, tmp_path):
        (tmp_path / RUNTIME).mkdir()
        containers_client.container_remove.side_effect = UnexpectedError("docker is down")

        with pytest.raises(UnexpectedError):
            await service.delete(server_id=1)

        assert (tmp_path / RUNTIME).exists()


def _run_installer(installer: Path, tmp_path: Path, rsync_exit_code: int) -> CompletedProcess:
    commands_dir = tmp_path / "commands"
    commands_dir.mkdir()

    for name, body in (
        ("rsync", f"exit {rsync_exit_code}"),
        ("steamcmd.sh", "echo \"Success! App '1' fully installed.\"")
    ):
        command = commands_dir / name
        command.write_text(f"#!/bin/bash\n{body}\n")
        command.chmod(0o755)

    return run(
        ["bash", str(installer)],
        env={
            "PATH": f"{commands_dir}:{environ['PATH']}",
            "INSTALLATION_DIR": str(tmp_path),
            "SERVER_ROOT": str(tmp_path / "server"),
            "APP_ID": "1",
            "HAS_SERVER_SETTINGS_OPTION": "true",
            "HAS_WHITELIST_OPTION": "true",
            "HAS_BANLIST_OPTION": "true",
            "HAS_ADMIN_LIST_OPTION": "true"
        },
        capture_output=True,
        text=True,
        timeout=20
    )


@pytest.mark.parametrize("installer", INSTALLERS, ids=lambda item: "/".join(item.relative_to(GAMES_DIR).parts[:2]))
class TestInstallerScripts:
    def test_copy_failure_fails_installer(self, installer, tmp_path):
        assert _run_installer(installer, tmp_path, rsync_exit_code=11).returncode == 1

    def test_successful_copy(self, installer, tmp_path):
        result = _run_installer(installer, tmp_path, rsync_exit_code=0)

        assert result.returncode == 0, result.stderr


def test_installers_are_found():
    assert len(INSTALLERS) == 11
