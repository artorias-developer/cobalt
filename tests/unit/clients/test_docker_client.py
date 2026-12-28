#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Host ports collection, request timeouts and image builds of the Docker client.

The Docker Engine API is replaced with an autospec socket client that answers "/containers/json";
the "docker build" CLI is replaced with a script that only sleeps.
"""

from asyncio import CancelledError, Event, create_task, sleep, start_unix_server, wait_for
from os import kill
from typing import Any, Dict, List, Optional
from unittest.mock import create_autospec

import pytest
from orjson import dumps

from domain.exceptions import ConflictError, UnexpectedError
from application.contracts.clients import AbstractSocketClient
from application.clients.containers.shared import ContainerReference
from application.clients.sockets.shared import SocketResponse
from infrastructure.clients.containers.docker import DockerClient
from infrastructure.clients.sockets.unix import UnixSocketClient


PORTS_LABEL = "cobalt_ports"


def _container(
    state: str,
    ports_label: Optional[str] = None,
    public_ports: Optional[List[Optional[int]]] = None
) -> Dict[str, Any]:
    return {
        "Id": "id",
        "State": state,
        "Labels": {PORTS_LABEL: ports_label} if ports_label is not None else {},
        "Ports": [
            {"PrivatePort": 1, "Type": "tcp", **({"PublicPort": port} if port else {})}
            for port in public_ports or []
        ]
    }


@pytest.fixture
def docker():
    """
    Returns a factory: docker(containers, status) -> (client, socket_client).
    """
    def make(containers: List[Dict[str, Any]], status: int = 200):
        socket_client = create_autospec(AbstractSocketClient, instance=True)
        socket_client.request.return_value = SocketResponse(status=status, body=dumps(containers))

        return DockerClient(socket_client=socket_client), socket_client

    return make


class TestContainersHostPorts:
    async def test_makes_single_request_for_all_containers(self, docker):
        client, socket_client = docker([
            _container("running", public_ports=[25565]),
            _container("exited", ports_label="40000"),
            _container("created", ports_label="40010")
        ])

        await client.containers_get_used_ports(ports_label=PORTS_LABEL)

        socket_client.request.assert_awaited_once()
        assert socket_client.request.await_args.kwargs["path"] == "/containers/json"
        assert socket_client.request.await_args.kwargs["params"] == {"all": True}

    async def test_running_ports_are_taken_from_list(self, docker):
        client, _ = docker([
            _container("running", public_ports=[25565, 25565, None]),
            _container("running", public_ports=[7777])
        ])

        assert await client.containers_get_used_ports(ports_label=PORTS_LABEL) == {25565, 7777}

    async def test_stopped_ports_are_taken_from_label(self, docker):
        client, _ = docker([
            _container("exited", ports_label="40000"),
            _container("created", ports_label="40010,40011,40012")
        ])

        assert await client.containers_get_used_ports(ports_label=PORTS_LABEL) == {40000, 40010, 40011, 40012}

    async def test_published_and_label_ports_are_merged(self, docker):
        client, _ = docker([
            _container("running", ports_label="40000,40001", public_ports=[40000, 40001]),
            _container("exited", ports_label="40010"),
            _container("running", public_ports=[443])
        ])

        assert await client.containers_get_used_ports(ports_label=PORTS_LABEL) == {40000, 40001, 40010, 443}

    async def test_stopped_without_label_is_ignored(self, docker):
        client, _ = docker([
            _container("exited"),
            {"Id": "bare", "State": "exited"}
        ])

        assert await client.containers_get_used_ports(ports_label=PORTS_LABEL) == set()

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("", set()),
            (",", set()),
            ("abc", set()),
            ("40000,,abc, 40001 ", {40000, 40001})
        ]
    )
    async def test_malformed_label_values_are_skipped(self, docker, value, expected):
        client, _ = docker([_container("exited", ports_label=value)])

        assert await client.containers_get_used_ports(ports_label=PORTS_LABEL) == expected

    async def test_list_failure_is_raised(self, docker):
        client, _ = docker([], status=500)

        with pytest.raises(UnexpectedError):
            await client.containers_get_used_ports(ports_label=PORTS_LABEL)


class TestContainerCreate:
    async def test_stop_grace_period_is_a_container_option(self, docker):
        client, socket_client = docker([], status=201)

        await client.container_create(image="image", name="server", stop_grace_period=65, restart_policy="no")

        config = socket_client.request.await_args.kwargs["json"]
        # Docker silently ignores "StopTimeout" inside "HostConfig".
        assert config["StopTimeout"] == 65
        assert "StopTimeout" not in config["HostConfig"]
        assert config["HostConfig"]["RestartPolicy"] == {"Name": "no"}

    async def test_size_of_log_files_is_limited(self, docker):
        client, socket_client = docker([], status=201)

        await client.container_create(image="image", name="server")

        assert socket_client.request.await_args.kwargs["json"]["HostConfig"]["LogConfig"] == {
            "Type": "json-file",
            "Config": {"max-size": "10m", "max-file": "3"}
        }


class TestContainerList:
    async def test_returns_names_without_leading_slash(self, docker):
        client, _ = docker([{"Id": "abc", "Names": ["/cobalt_server_1"]}])

        assert await client.container_list() == [ContainerReference(container_id="abc", names=["cobalt_server_1"])]


class TestContainerExecute:
    async def test_stopped_container_conflicts(self, docker):
        client, _ = docker([], status=409)

        with pytest.raises(ConflictError):
            await client.container_execute(container_name="server", command=["true"])


class TestRequestTimeouts:
    @pytest.mark.parametrize("method, arguments, status, timeout", [
        ("container_list", {}, 200, 30),
        ("container_start", {"container_name": "server"}, 204, 30),
        ("container_stop", {"container_name": "server", "timeout": 60}, 204, 90),
        ("container_restart", {"container_name": "server", "timeout": 45}, 204, 75),
        ("container_remove", {"container_name": "server"}, 204, 600),
        ("image_remove", {"image": "server"}, 200, 600),
        ("image_prune", {}, 200, 600),
        ("volume_prune", {}, 200, 600),
        ("builder_prune", {}, 200, 600),
        ("container_wait", {"container_name": "server"}, 200, None)
    ])
    async def test_request_gets_its_timeout(self, docker, method, arguments, status, timeout):
        client, socket_client = docker([], status=status)

        await getattr(client, method)(**arguments)

        assert socket_client.request.await_args.kwargs["timeout"] == timeout

    async def test_hung_docker_raises_error(self, tmp_path, monkeypatch):
        monkeypatch.setattr(DockerClient, "_CLEANUP_TIMEOUT_SECONDS", 0.1)
        socket_path = str(tmp_path / "docker.sock")
        released = Event()

        async def never_answer(_, writer):
            await released.wait()
            writer.close()

        server = await start_unix_server(never_answer, path=socket_path)

        try:
            async with UnixSocketClient(socket_path=socket_path, base_url="http://docker") as socket_client:
                client = DockerClient(socket_client=socket_client, socket_path=socket_path)

                with pytest.raises(UnexpectedError):
                    await wait_for(client.container_remove(container_name="server"), timeout=5)
        finally:
            released.set()
            server.close()


class TestImageBuildEnvironment:
    async def test_build_does_not_get_backend_secrets(self, tmp_path, monkeypatch):
        monkeypatch.setenv("POSTGRES_PASSWORD", "secret")
        monkeypatch.setenv("HTTPS_PROXY", "http://proxy:3128")

        environment_file = tmp_path / "build.env"
        cli = tmp_path / "docker"
        cli.write_text(f'#!/bin/sh\nenv > "{environment_file}"\n')
        cli.chmod(0o755)

        client = DockerClient(
            socket_client=create_autospec(AbstractSocketClient, instance=True),
            docker_cli=str(cli)
        )

        await client.image_build(context_path=tmp_path, tag="cobalt_upgrader_1")

        environment = environment_file.read_text()

        assert "POSTGRES_PASSWORD" not in environment
        assert "HTTPS_PROXY=http://proxy:3128" in environment
        assert "DOCKER_HOST=unix:///var/run/docker.sock" in environment


class TestImageBuildCancel:
    async def test_cancel_stops_docker_build_process(self, tmp_path):
        pid_file = tmp_path / "build.pid"
        cli = tmp_path / "docker"
        cli.write_text(f'#!/bin/sh\necho $$ > "{pid_file}"\nexec sleep 30\n')
        cli.chmod(0o755)

        client = DockerClient(
            socket_client=create_autospec(AbstractSocketClient, instance=True),
            docker_cli=str(cli)
        )

        build = create_task(client.image_build(context_path=tmp_path, tag="cobalt_upgrader_1"))

        for _ in range(200):
            if pid_file.exists() and pid_file.read_text().strip():
                break
            await sleep(0.01)

        pid = int(pid_file.read_text())
        build.cancel()

        with pytest.raises(CancelledError):
            await build

        with pytest.raises(ProcessLookupError):
            kill(pid, 0)
