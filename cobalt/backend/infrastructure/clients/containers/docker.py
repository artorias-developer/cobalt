#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime, timezone
from os import environ
from pathlib import Path
from asyncio import CancelledError, create_subprocess_exec, wait_for
from asyncio.subprocess import PIPE, STDOUT, Process
from codecs import getincrementaldecoder
from tempfile import TemporaryDirectory
from typing import Dict, Optional, Any, List, AsyncGenerator, Union, Tuple, Literal, Set
from urllib.parse import quote

from orjson import dumps

from domain.exceptions import (
    ConflictError,
    NotFoundError,
    UnexpectedError
)
from application.contracts.clients import AbstractContainersClient
from application.contracts.clients import AbstractSocketClient
from application.clients.sockets.shared import (
    SocketError,
    SocketResponse
)
from application.clients.containers.shared import (
    ContainerLog,
    ContainerStatus
)


class ContainerHandle:
    """
    Lightweight container reference returned by "container_list". Exposes the same "show" and "delete" methods the
    cleanup code uses.
    """
    id: str
    names: List[str]

    def __init__(
        self,
        client: "DockerClient",
        container_id: str,
        names: List[str]
    ):
        self._client = client

        self.id = container_id
        self.names = names

    async def show(self) -> Dict[str, Any]:
        """
        Gets the full container inspect.

        Parameters:
        - None.

        Returns:
        - Dict: Container inspect.
        """
        return await self._client._container_inspect(self.id)

    async def delete(
        self,
        force: bool = False,
        v: bool = False
    ) -> None:
        """
        Removes a container.

        Parameters:
        - force: Force removal of running container.
        - v: Remove associated volumes.

        Returns:
        - None.
        """
        await self._client.container_remove(
            container_name=self.id,
            force=force,
            volumes=v
        )


class DockerClient(AbstractContainersClient):
    """
    Docker client. Talks to the Docker Engine API through a socket client, images are built with "docker build" CLI,
    because the BuildKit builder is only available there (the HTTP build endpoint needs a gRPC session for it).
    """
    _NANOSECONDS_IN_SECOND = 1_000_000_000
    _CATCHUP_LIMIT = 500
    _BUILD_ERROR_TAIL = 3000
    _BUILD_TERMINATE_TIMEOUT_SECONDS = 10
    _REQUEST_TIMEOUT_SECONDS = 30
    _CLEANUP_TIMEOUT_SECONDS = 600
    _BUILD_ENVIRONMENT_VARIABLES = (
        "PATH",
        "HOME",
        "TMPDIR",
        "DOCKER_CONFIG",
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "NO_PROXY",
        "http_proxy",
        "https_proxy",
        "no_proxy"
    )
    _BUILD_FLAGS = {
        "nocache": "--no-cache",
        "pull": "--pull"
    }
    _BUILD_OPTIONS = {
        "target": "--target",
        "platform": "--platform",
        "network": "--network"
    }

    socket_client: AbstractSocketClient
    socket_path: str
    docker_cli: str

    def __init__(
        self,
        socket_client: AbstractSocketClient,
        socket_path: str = "/var/run/docker.sock",
        docker_cli: str = "docker"
    ):
        self.socket_client = socket_client
        self.socket_path = socket_path
        self.docker_cli = docker_cli

    async def initialize(self) -> None:
        """
        Open the underlying socket client session and prepare the client for use. Should be called on application
        startup if the client isn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.socket_client.initialize()

    async def close(self) -> None:
        """
        Close the underlying socket client session and free its connections. Should be called on application shutdown if
        the client wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.socket_client.close()

    async def _call(
        self,
        path: str,
        error: UnexpectedError,
        method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"] = "GET",
        ok: Tuple[int, ...] = (200,),
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Any] = None,
        not_found: Optional[NotFoundError] = None,
        conflict: Optional[ConflictError] = None,
        timeout: Optional[float] = _REQUEST_TIMEOUT_SECONDS
    ) -> SocketResponse:
        """
        Performs a request and maps the failures to domain exceptions.

        Parameters:
        - path: Request path.
        - error: Exception raised on connection errors, timeouts and unexpected statuses.
        - method: HTTP method.
        - ok: Statuses considered successful.
        - params: Query params.
        - json: JSON body.
        - not_found: Exception raised on 404, if it is expected.
        - conflict: Exception raised on 409, if it is expected.
        - timeout: Request timeout in seconds. None means no timeout.

        Returns:
        - SocketResponse: Successful response.

        Raises:
        - UnexpectedError: The given `error`, if the request fails or the status is not expected.
        - NotFoundError: The given `not_found`, if the status is 404.
        - ConflictError: The given `conflict`, if the status is 409.
        """
        try:
            response = await self.socket_client.request(
                path=path,
                method=method,
                params=params,
                json=json,
                timeout=timeout
            )
        except SocketError as e:
            raise error from e

        if response.status in ok:
            return response

        if response.status == 404 and not_found is not None:
            raise not_found

        if response.status == 409 and conflict is not None:
            raise conflict

        raise error

    async def _container_inspect(
        self,
        container_name: str
    ) -> Dict[str, Any]:
        """
        Gets the container inspect by name or ID.

        Parameters:
        - container_name: Container name or ID.

        Returns:
        - Dict: Container inspect.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        response = await self._call(
            path=f"/containers/{quote(container_name, safe='')}/json",
            error=UnexpectedError('Error while inspecting container "{name}"', name=container_name),
            not_found=NotFoundError('Container "{name}" not found', name=container_name)
        )

        return response.json()

    def _parse_docker_timestamp(
        self,
        raw_timestamp: str
    ) -> Optional[int]:
        """
        Parses Docker log timestamp to nanoseconds since epoch.

        Docker returns timestamps in RFC3339Nano format, for example "2026-11-07T19:46:12.123456789Z". Trailing zeros of
        the fractional part are trimmed by Docker, and the fractional part is absent when it is zero.

        Parameters:
        - raw_timestamp: Timestamp string as returned by Docker.

        Returns:
        - int: Nanoseconds since epoch, or None if the string is not a valid timestamp.
        """
        try:
            date_part, _, fractional_part = raw_timestamp.rstrip("Z").partition(".")

            parsed_datetime = datetime.strptime(
                date_part,
                "%Y-%m-%dT%H:%M:%S"
            ).replace(tzinfo=timezone.utc)

            fractional_nanoseconds = int(fractional_part.ljust(9, "0")[:9])

            return int(parsed_datetime.timestamp()) * self._NANOSECONDS_IN_SECOND + fractional_nanoseconds
        except ValueError:
            return None

    def _parse_log_line(
        self,
        line: str,
        keep_timestamp: bool
    ) -> ContainerLog:
        """
        Converts raw Docker log line to :class:`ContainerLog` object.

        The line is expected to start with the Docker timestamp followed by a space. If the timestamp can not be parsed,
        the line is returned as is without timestamp.

        Parameters:
        - line: Raw log line with Docker timestamp prefix.
        - keep_timestamp: Whether to keep the Docker timestamp prefix in the message.

        Returns:
        - ContainerLog: :class:`ContainerLog`.
        """
        raw_timestamp, separator, message_without_timestamp = line.partition(" ")

        timestamp_nanoseconds = (
            self._parse_docker_timestamp(raw_timestamp)
            if separator
            else None
        )

        if timestamp_nanoseconds is None:
            return ContainerLog(message=line)

        return ContainerLog(
            message=line if keep_timestamp else message_without_timestamp,
            timestamp_nanoseconds=timestamp_nanoseconds
        )

    def _build_logs_params(
        self,
        tail: int,
        follow: bool,
        since_nanoseconds: Optional[int]
    ) -> Dict[str, Any]:
        """
        Builds query parameters for Docker logs endpoint.

        Docker timestamps are always requested, because they are used as a cursor. When since is set, tail is limited to
        the catch-up limit, since Docker applies tail after the since filter.

        Parameters:
        - tail: Number of lines from end.
        - follow: Whether to follow the log stream.
        - since_nanoseconds: Only logs since this time (nanoseconds since epoch).

        Returns:
        - Dict: Query parameters.
        """
        params: Dict = {
            "stdout": True,
            "stderr": True,
            "follow": follow,
            "tail": tail,
            "timestamps": True
        }

        if since_nanoseconds is not None:
            params["tail"] = min(tail or self._CATCHUP_LIMIT, self._CATCHUP_LIMIT)
            params["since"] = (
                f"{since_nanoseconds // self._NANOSECONDS_IN_SECOND}"
                f".{since_nanoseconds % self._NANOSECONDS_IN_SECOND:09d}"
            )

        return params

    async def image_build(
        self,
        context_path: Path,
        container_file: Optional[str] = None,
        tag: Optional[str] = None,
        build_args: Optional[Dict[str, Any]] = None,
        labels: Optional[Dict[str, str]] = None,
        **kwargs: Any
    ) -> str:
        """
        Builds the image from containerfile using "docker build" with BuildKit.

        Parameters:
        - context_path: Path to build context.
        - container_file: Container file to build, relative to the context.
        - tag: Image tag.
        - build_args: Build arguments.
        - labels: Image labels.
        - **kwargs: Build options: nocache, pull, target, platform, network.

        Returns:
        - str: Built image ID or tag. When the calling task is canceled, the "docker build" process is stopped, so
          BuildKit cancels the build instead of finishing it in the background.

        Raises:
        - ValueError: If an unknown build option is given.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        unknown = set(kwargs) - set(self._BUILD_FLAGS) - set(self._BUILD_OPTIONS)

        if unknown:
            raise ValueError(f"Unsupported build options: {', '.join(sorted(unknown))}")

        with TemporaryDirectory() as temp_dir:
            iid_file = Path(temp_dir) / "image.id"

            command = [
                self.docker_cli,
                "build",
                "--progress=plain",
                "--iidfile", str(iid_file)
            ]

            if container_file:
                command += ["--file", str(Path(context_path) / container_file)]

            if tag:
                command += ["--tag", tag]

            for key, value in (build_args or {}).items():
                command += ["--build-arg", f"{key}={value}"]

            for key, value in (labels or {}).items():
                command += ["--label", f"{key}={value}"]

            for key, flag in self._BUILD_FLAGS.items():
                if kwargs.get(key):
                    command.append(flag)

            for key, flag in self._BUILD_OPTIONS.items():
                if kwargs.get(key):
                    command += [flag, str(kwargs[key])]

            command.append(str(context_path))

            # Only the listed variables: the build must not see the secrets of the dashboard.
            env = {
                **{
                    name: environ[name]
                    for name in self._BUILD_ENVIRONMENT_VARIABLES
                    if name in environ
                },
                "DOCKER_BUILDKIT": "1",
                "DOCKER_HOST": f"unix://{self.socket_path}"
            }

            try:
                process = await create_subprocess_exec(
                    *command,
                    stdout=PIPE,
                    stderr=STDOUT,
                    env=env
                )

                try:
                    output, _ = await process.communicate()
                except CancelledError:
                    await self._stop_process(
                        process=process
                    )

                    raise
            except OSError as e:
                raise UnexpectedError(
                    'Error while building image "{tag}": cannot run "{cli}"',
                    tag=tag,
                    cli=self.docker_cli
                ) from e

            if process.returncode != 0:
                tail = output.decode("utf-8", errors="replace")[-self._BUILD_ERROR_TAIL:]

                raise UnexpectedError(
                    'Error while building image "{tag}":\n{output}',
                    tag=tag,
                    output=tail
                )

            image_id = iid_file.read_text().strip() if iid_file.exists() else None

        return image_id or tag

    async def _stop_process(
        self,
        process: Process
    ) -> None:
        """
        Stops a child process: terminates it, and kills it if it does not exit in time.

        Parameters:
        - process: Running "docker build" process.

        Returns:
        - None.
        """
        if process.returncode is not None:
            return

        try:
            process.terminate()
        except ProcessLookupError:
            return

        try:
            await wait_for(
                process.wait(),
                timeout=self._BUILD_TERMINATE_TIMEOUT_SECONDS
            )
        except TimeoutError:
            process.kill()
            await process.wait()

    async def image_remove(
        self,
        image: str,
        force: bool = False,
        no_prune: bool = False
    ) -> None:
        """
        Removes docker image.

        Parameters:
        - image: Image name or ID
        - force: Force remove even if used
        - no_prune: Do not delete untagged parents

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the image does not exist.
        """
        await self._call(
            path=f"/images/{quote(image, safe='/:@')}",
            method="DELETE",
            params={
                "force": force,
                "noprune": no_prune
            },
            timeout=self._CLEANUP_TIMEOUT_SECONDS,
            error=UnexpectedError('Error while removing image "{image}"', image=image),
            not_found=NotFoundError('Image "{image}" not found', image=image)
        )

    async def image_prune(
        self,
        filters: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Removes the images that no container uses.

        Parameters:
        - filters: Filters to apply.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        await self._call(
            path="/images/prune",
            method="POST",
            params={
                "filters": dumps(filters).decode() if filters else None
            },
            timeout=self._CLEANUP_TIMEOUT_SECONDS,
            error=UnexpectedError("Error while pruning images")
        )

    async def container_list(
        self,
        all_containers: bool = False,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Any]:
        """
        Lists containers.

        Parameters:
        - all_containers: Get all the containers.
        - filters: Filters to apply.

        Returns:
        - List: References to the containers.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        response = await self._call(
            path="/containers/json",
            params={
                "all": all_containers,
                "filters": dumps(filters).decode() if filters else None
            },
            error=UnexpectedError("Error while listing containers")
        )

        return [
            ContainerHandle(
                client=self,
                container_id=item["Id"],
                names=[name.lstrip("/") for name in item.get("Names", [])]
            )
            for item in response.json()
        ]

    async def container_create(
        self,
        image: str,
        name: Optional[str] = None,
        ports: Optional[Dict[int, int]] = None,
        volumes: Optional[Dict[str, Dict[str, str]]] = None,
        environment: Optional[Dict[str, str]] = None,
        labels: Optional[Dict[str, str]] = None,
        command: Optional[Union[str, List[str]]] = None,
        entrypoint: Optional[List[str]] = None,
        **kwargs: Any
    ) -> None:
        """
        Creates a container. It is not started, see :meth:`container_start`.

        Parameters:
        - image: Image name or ID.
        - name: Container name.
        - ports: Port mappings {container_port: host_port}.
        - volumes: Volume mappings {host_path: {'bind': container_path, 'mode': 'rw'}}.
        - environment: Environment variables.
        - labels: Container labels.
        - command: Command to run.
        - entrypoint: Entrypoint override.
        - **kwargs: Keyword arguments.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        config = {
            "Image": image,
            "AttachStdin": kwargs.get("stdin_open", False),
            "AttachStdout": True,
            "AttachStderr": True,
            "Tty": kwargs.get("tty", False),
            "OpenStdin": kwargs.get("stdin_open", False),
            "StdinOnce": False,
            "StopTimeout": kwargs.get("stop_grace_period", 30),
            "HostConfig": {
                "RestartPolicy": {
                    "Name": kwargs.get("restart_policy", "unless-stopped")
                },
                "Init": kwargs.get("init", False)
            }
        }

        if name:
            config["Hostname"] = name

        if ports:
            port_bindings = {}

            for container_port, host_port in ports.items():
                if isinstance(container_port, str) and "/" in container_port:
                    key = container_port
                else:
                    key = f"{container_port}/tcp"

                port_bindings[key] = [{"HostPort": str(host_port)}]

            config["HostConfig"]["PortBindings"] = port_bindings

        if volumes:
            binds = []

            for host_path, vol_config in volumes.items():
                container_path = vol_config.get("bind", vol_config)
                mode = vol_config.get("mode", "rw") if isinstance(vol_config, dict) else "rw"
                binds.append(f"{host_path}:{container_path}:{mode}")

            config["HostConfig"]["Binds"] = binds

        if environment:
            config["Env"] = [f"{k}={v}" for k, v in environment.items()]

        if labels:
            config["Labels"] = labels

        if command:
            config["Cmd"] = command if isinstance(command, list) else ["/bin/sh", "-c", command]

        if entrypoint:
            config["Entrypoint"] = entrypoint

        if "security_opt" in kwargs:
            config["HostConfig"]["SecurityOpt"] = kwargs["security_opt"]

        if "network_mode" in kwargs:
            config["HostConfig"]["NetworkMode"] = kwargs["network_mode"]

        if "config_variables" in kwargs:
            config.update(kwargs["config_variables"])

        await self._call(
            path="/containers/create",
            method="POST",
            params={
                "name": name
            },
            json=config,
            ok=(201,),
            error=UnexpectedError('Error while creating container "{name}"', name=name)
        )

    async def container_start(
        self,
        container_name: str
    ) -> None:
        """
        Starts a container.

        Parameters:
        - container_name: Name of the container.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        await self._call(
            path=f"/containers/{quote(container_name, safe='')}/start",
            method="POST",
            ok=(204, 304),
            error=UnexpectedError('Error while starting container "{name}"', name=container_name),
            not_found=NotFoundError('Container "{name}" not found', name=container_name)
        )

    async def container_stop(
        self,
        container_name: str,
        timeout: int = 60
    ) -> None:
        """
        Stops a container. If it does not stop in time it is killed.

        Parameters:
        - container_name: Name of the container.
        - timeout: Seconds to wait before forceful stop.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        await self._call(
            path=f"/containers/{quote(container_name, safe='')}/stop",
            method="POST",
            params={
                "t": timeout
            },
            timeout=timeout + self._REQUEST_TIMEOUT_SECONDS,
            ok=(204, 304),
            error=UnexpectedError('Error while stopping container "{name}"', name=container_name),
            not_found=NotFoundError('Container "{name}" not found', name=container_name)
        )

    async def container_remove(
        self,
        container_name: str,
        force: bool = False,
        volumes: bool = False
    ) -> None:
        """
        Removes a container.

        Parameters:
        - container_name: Name of the container.
        - force: Force removal of running container.
        - volumes: Remove associated volumes.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        await self._call(
            path=f"/containers/{quote(container_name, safe='')}",
            method="DELETE",
            params={
                "force": force,
                "v": volumes
            },
            # 409: the container is already being removed.
            ok=(204, 409) if force else (204,),
            timeout=self._CLEANUP_TIMEOUT_SECONDS,
            error=UnexpectedError('Error while removing container "{name}"', name=container_name),
            not_found=NotFoundError('Container "{name}" not found', name=container_name)
        )

    async def container_restart(
        self,
        container_name: str,
        timeout: int = 60
    ) -> None:
        """
        Stops a container and starts it again.

        Parameters:
        - container_name: Name of the container.
        - timeout: Seconds to wait before forceful restart.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        await self._call(
            path=f"/containers/{quote(container_name, safe='')}/restart",
            method="POST",
            params={
                "t": timeout
            },
            timeout=timeout + self._REQUEST_TIMEOUT_SECONDS,
            ok=(204,),
            error=UnexpectedError('Error while restarting container "{name}"', name=container_name),
            not_found=NotFoundError('Container "{name}" not found', name=container_name)
        )

    async def container_wait(
        self,
        container_name: str
    ) -> Dict[str, Any]:
        """
        Waits until a container has finished.

        Parameters:
        - container_name: Name of the container.

        Returns:
        - Dict: Wait result with the "StatusCode" exit code.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        response = await self._call(
            path=f"/containers/{quote(container_name, safe='')}/wait",
            method="POST",
            # An installation can take hours.
            timeout=None,
            error=UnexpectedError('Error while waiting for container "{name}"', name=container_name),
            not_found=NotFoundError('Container "{name}" not found', name=container_name)
        )

        return response.json()

    @staticmethod
    async def _iter_log_lines(
        chunks: AsyncGenerator[bytes, None],
        tty: bool
    ) -> AsyncGenerator[str, None]:
        """
        Turns the raw logs stream into text lines. Without TTY the stream is multiplexed: every frame is an 8-byte
        header (stream type, 3 zero bytes, big-endian payload size) followed by the payload.

        Parameters:
        - chunks: Raw chunks of the logs stream.
        - tty: Whether the container has a TTY, then the stream is plain.

        Returns:
        - AsyncGenerator: Lines with their trailing newline.
        """
        # A character can be split between two chunks.
        decoder = getincrementaldecoder("utf-8")(errors="replace")
        buffer = bytearray()
        text = ""

        async for chunk in chunks:
            payloads = []

            if tty:
                payloads.append(chunk)
            else:
                buffer.extend(chunk)

                while len(buffer) >= 8:
                    size = int.from_bytes(buffer[4:8], "big")

                    if len(buffer) < 8 + size:
                        break

                    payloads.append(bytes(buffer[8:8 + size]))
                    del buffer[:8 + size]

            for payload in payloads:
                text += decoder.decode(payload)

                while (index := text.find("\n")) != -1:
                    yield text[:index + 1]
                    text = text[index + 1:]

        text += decoder.decode(b"", final=True)

        if text:
            yield text

    async def container_logs(
        self,
        container_name: str,
        tail: int = 300,
        timestamps: bool = False,
        since_nanoseconds: Optional[int] = None
    ) -> List[ContainerLog]:
        """
        Gets the latest log lines of a container.

        Parameters:
        - container_name: Name of the container.
        - tail: Number of lines from end.
        - timestamps: Keep Docker timestamps in message.
        - since_nanoseconds: Only logs since this time (nanoseconds since epoch).

        Returns:
        - List: :class:`ContainerLog` objects.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        error = UnexpectedError('Error while getting logs for container "{name}"', name=container_name)

        inspect = await self._container_inspect(container_name)
        tty = inspect.get("Config", {}).get("Tty", False)

        try:
            return [
                self._parse_log_line(line, keep_timestamp=timestamps)
                async for line in self._iter_log_lines(
                    chunks=self.socket_client.stream(
                        path=f"/containers/{quote(container_name, safe='')}/logs",
                        params=self._build_logs_params(
                            tail=tail,
                            follow=False,
                            since_nanoseconds=since_nanoseconds
                        ),
                        timeout=self._REQUEST_TIMEOUT_SECONDS
                    ),
                    tty=tty
                )
            ]
        except SocketError as e:
            if e.status == 404:
                raise NotFoundError('Container "{name}" not found', name=container_name) from e

            raise error from e

    async def container_stream_logs(
        self,
        container_name: str,
        tail: int = 0,
        timestamps: bool = False,
        since_nanoseconds: Optional[int] = None
    ) -> AsyncGenerator[ContainerLog, Any]:
        """
        Yields the log lines of a container as they are written, until it stops.

        Parameters:
        - container_name: Name of the container.
        - tail: Number of lines from end to start with.
        - timestamps: Keep Docker timestamps in message.
        - since_nanoseconds: Only logs since this time (nanoseconds since epoch). When set, up to the catch-up limit of
          the latest missed lines is returned first.

        Returns:
        - AsyncGenerator: :class:`ContainerLog`.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        inspect = await self._container_inspect(container_name)
        tty = inspect.get("Config", {}).get("Tty", False)

        try:
            async for line in self._iter_log_lines(
                chunks=self.socket_client.stream(
                    path=f"/containers/{quote(container_name, safe='')}/logs",
                    params=self._build_logs_params(
                        tail=tail,
                        follow=True,
                        since_nanoseconds=since_nanoseconds
                    )
                ),
                tty=tty
            ):
                yield self._parse_log_line(line, keep_timestamp=timestamps)
        except SocketError as e:
            if e.status == 404:
                raise NotFoundError('Container "{name}" not found', name=container_name) from e

            raise UnexpectedError(
                'Error while streaming logs for container "{name}"',
                name=container_name
            ) from e

    async def container_status(
        self,
        container_name: str
    ) -> ContainerStatus:
        """
        Gets whether a container runs and the port it publishes.

        Parameters:
        - container_name: Name of the container.

        Returns:
        - ContainerStatus: :class:`ContainerStatus`.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        inspect = await self._container_inspect(container_name)

        running = inspect["State"]["Running"]

        host_port = None
        # The configured bindings, a stopped container has no active ones.
        port_bindings = inspect.get("HostConfig", {}).get("PortBindings") or {}

        for bindings in port_bindings.values():
            if bindings:
                host_port = int(bindings[0]["HostPort"])
                break

        return ContainerStatus(
            running=running,
            port=host_port
        )

    async def container_execute(
        self,
        container_name: str,
        command: List[str]
    ) -> None:
        """
        Runs a command inside a running container.

        Parameters:
        - container_name: Name of the container.
        - command: Command to execute.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the container does not exist.
        - ConflictError: If the container is not running.
        """
        error = UnexpectedError('Error while executing command in container "{name}"', name=container_name)

        created = await self._call(
            path=f"/containers/{quote(container_name, safe='')}/exec",
            method="POST",
            json={
                "Cmd": command,
                "AttachStdout": True,
                "AttachStderr": True
            },
            ok=(201,),
            error=error,
            not_found=NotFoundError('Container "{name}" not found', name=container_name),
            conflict=ConflictError('Container "{name}" is not running', name=container_name)
        )

        await self._call(
            path=f"/exec/{created.json()['Id']}/start",
            method="POST",
            json={
                "Detach": True,
                "Tty": False
            },
            error=error
        )

    async def containers_get_used_ports(
        self,
        ports_label: str
    ) -> Set[int]:
        """
        Gets ports used by containers: published by running ones and listed in the ports label (comma-separated port
        numbers), which also covers stopped ones.

        Parameters:
        - ports_label: Label with the container host ports.

        Returns:
        - Set: Host port numbers.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        response = await self._call(
            path="/containers/json",
            params={
                "all": True
            },
            error=UnexpectedError("Error while listing containers")
        )

        ports = set()

        for item in response.json():
            for port in item.get("Ports") or []:
                if port.get("PublicPort"):
                    ports.add(int(port["PublicPort"]))

            labels = item.get("Labels") or {}

            for port in (labels.get(ports_label) or "").split(","):
                if port.strip().isdigit():
                    ports.add(int(port))

        return ports

    async def volume_prune(
        self,
        filters: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Removes the volumes that no container uses.

        Parameters:
        - filters: Filters to apply.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        await self._call(
            path="/volumes/prune",
            method="POST",
            params={
                "filters": dumps(filters).decode() if filters else None
            },
            timeout=self._CLEANUP_TIMEOUT_SECONDS,
            error=UnexpectedError("Error while pruning volumes")
        )

    async def builder_prune(
        self,
        reserved_space: Optional[int] = None,
        max_used_space: Optional[int] = None,
        min_free_space: Optional[int] = None,
        all_cache: bool = False,
        filters: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Removes the build cache.

        Parameters:
        - reserved_space: Amount of disk space in bytes to keep for cache.
        - max_used_space: Maximum amount of disk space allowed to keep for cache.
        - min_free_space: Target amount of free disk space after pruning.
        - all_cache: Remove all types of build cache.
        - filters: Filters to apply.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        await self._call(
            path="/build/prune",
            method="POST",
            params={
                "reserved-space": reserved_space,
                "max-used-space": max_used_space,
                "min-free-space": min_free_space,
                "all": all_cache or None,
                "filters": dumps(filters).decode() if filters else None
            },
            timeout=self._CLEANUP_TIMEOUT_SECONDS,
            error=UnexpectedError("Error while pruning builder cache")
        )