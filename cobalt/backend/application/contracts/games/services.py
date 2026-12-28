#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from os import path
from re import compile as re_compile
from asyncio import CancelledError, Lock
from abc import ABC, abstractmethod
from pathlib import Path
from secrets import choice
from string import ascii_letters, digits
from socket import socket, AF_INET, SOCK_STREAM
from typing import Optional, Dict, Any, Union, Set, ClassVar, List, Literal, overload

from aiofiles import os, open
from aioshutil import rmtree

from domain.enums import (
    ServerStateEnum,
    EnvironmentEnum
)
from domain.exceptions import NotFoundError, ConflictError, UnexpectedError
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.clients import AbstractContainersClient
from application.contracts.services import AbstractServersService as CoreServersService
from application.contracts.loggers import AbstractLogger
from application.clients.containers.shared import ContainerConstants, ContainerParameters
from application.managers.events.shared import ServerEventEnum
from application.managers.connections.shared import RoomsConstants
from application.dtos import ServerUpdateDto


class AbstractServersService(ABC):
    """
    Containers of the servers of one loader: installs, upgrades, runs and deletes them. A loader only describes its
    image, ports and variables in :meth:`create` and :meth:`upgrade`, the steps around them are the same for all games.
    """
    _CONTAINER_INSTALLER_FILE = "Container.installer"
    _CONTAINER_RUNTIME_FILE = "Container.runtime"
    _CONTAINER_UPGRADER_FILE = "Container.upgrader"
    _UPGRADER_STOP_TIMEOUT_SECONDS: ClassVar[int] = 30
    _RUNTIME_STOP_TIMEOUT_SECONDS: ClassVar[int] = 65
    _STEAM_BUILD_ID_PATTERN = re_compile(r'"buildid"\s+"(\d+)"')
    _SERVER_LABELS: ClassVar[Dict[str, str]] = {
        "cobalt_server": "true"
    }

    _reserved_ports: ClassVar[Dict[int, Set[int]]] = {}
    _ports_lock: ClassVar[Lock] = Lock()

    # A game that implements "upgrade" sets it to True; otherwise the upgrade request is rejected.
    is_upgrade_supported: ClassVar[bool] = False

    build_dir: Path
    app_containers_dir: Path
    host_containers_dir: Path
    core_servers_service: CoreServersService
    containers_client: AbstractContainersClient
    connections_manager: AbstractConnectionsManager
    logger: AbstractLogger
    app_environment: EnvironmentEnum

    def __init__(
        self,
        build_dir: Path,
        app_containers_dir: Path,
        host_containers_dir: Path,
        core_servers_service: CoreServersService,
        containers_client: AbstractContainersClient,
        connections_manager: AbstractConnectionsManager,
        logger: AbstractLogger,
        app_environment: EnvironmentEnum
    ):
        self.build_dir = build_dir
        self.app_containers_dir = app_containers_dir
        self.host_containers_dir = host_containers_dir
        self.core_servers_service = core_servers_service
        self.containers_client = containers_client
        self.connections_manager = connections_manager
        self.logger = logger
        self.app_environment = app_environment

    async def _remove_container(
        self,
        container_name: str
    ) -> bool:
        """
        Removes an existing server container.

        Parameters:
        - container_name: Name of the container.

        Returns:
        - bool: False if it is still there because of an error.
        """
        try:
            await self.containers_client.container_remove(
                container_name=container_name,
                force=True,
                volumes=True
            )
        except NotFoundError:
            pass
        except Exception:
            self.logger.exception(f'Error while removing container "{container_name}":')

            return False

        return True

    async def _remove_image(
        self,
        image_name: str
    ) -> None:
        """
        Removes an existing server image.

        Parameters:
        - image_name: Image name.

        Returns:
        - None.
        """
        try:
            await self.containers_client.image_remove(
                image=image_name,
                force=True
            )
        except NotFoundError:
            pass
        except Exception:
            self.logger.exception(f'Error while removing image "{image_name}":')

    async def _cleanup_container_resources(
        self,
        container_name: str
    ) -> None:
        """
        Removes a container and its associated image.

        Parameters:
        - container_name: Container name (also used as image name).

        Returns:
        - None.
        """
        await self._remove_container(
            container_name=container_name
        )

        await self._remove_image(
            image_name=container_name
        )

    async def _cleanup_upgrader_resources(
        self,
        container_name: str
    ) -> None:
        """
        Stops the upgrader, so it puts the saved server files back, and removes its container and image.

        Parameters:
        - container_name: Upgrader container name (also used as image name).

        Returns:
        - None.
        """
        try:
            await self.containers_client.container_stop(
                container_name=container_name,
                timeout=self._UPGRADER_STOP_TIMEOUT_SECONDS
            )
        except NotFoundError:
            pass
        except Exception:
            self.logger.exception(f'Error while stopping container "{container_name}":')

        await self._cleanup_container_resources(
            container_name=container_name
        )

    async def _update_server_state(
        self,
        server_id: int,
        state: Optional[ServerStateEnum] = None,
        version: Optional[str] = None,
        with_container_status: bool = False
    ) -> None:
        """
        Updates server and sends new data to all subscribers. If the install/upgrade was canceled, only a canceled state
        can be written, so a running job can never overwrite the cancel.

        Parameters:
        - server_id: ID of the server.
        - state: Server state.
        - version: Server version.
        - with_container_status: Whether to include the container running status.

        Returns:
        - None.

        Raises:
        - ConflictError: If the install/upgrade was canceled.
        """
        if state not in (
            ServerStateEnum.INSTALL_CANCELED,
            ServerStateEnum.UPGRADE_CANCELED
        ) and await self._is_server_canceled(server_id=server_id):
            raise ConflictError("Server {server_id} was canceled", server_id=server_id)

        request_dto = ServerUpdateDto(
            state=state,
            version=version
        )

        await self.core_servers_service.update_one(
            server_id=server_id,
            dto=request_dto
        )

        server_data: Dict[str, Any] = {
            "server_id": server_id
        }

        if state is not None:
            server_data["state"] = state

        if version is not None:
            server_data["version"] = version

        if with_container_status:
            container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
                server_id=server_id
            )

            try:
                status = await self.containers_client.container_status(
                    container_name=container_name
                )
            except Exception:
                self.logger.exception(f'Error while getting status of container "{container_name}":')
                status = None

            if status is not None:
                server_data["running"] = status.running

        await self.connections_manager.send_to_room(
            room_name=RoomsConstants.SERVERS_STATES_KEY,
            data={
                "type": "message",
                "event": ServerEventEnum.SERVER_STATE,
                "data": server_data
            }
        )

    async def _is_server_canceled(
        self,
        server_id: int
    ) -> bool:
        """
        Checks whether the current install/upgrade of the server was canceled.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - bool: True if the server is in a canceled state.
        """
        try:
            server = await self.core_servers_service.get_one_by_id(
                server_id=server_id
            )
        except NotFoundError:
            return False

        return server.state in (
            ServerStateEnum.INSTALL_CANCELED,
            ServerStateEnum.UPGRADE_CANCELED
        )

    async def _mark_server_failed_unless_canceled(
        self,
        server_id: int,
        state: ServerStateEnum,
        with_container_status: bool = False
    ) -> bool:
        """
        Sets a failed state unless the operation was canceled.

        Parameters:
        - server_id: ID of the server.
        - state: :class:`ServerStateEnum` value.
        - with_container_status: Whether to send the runtime container status with the state.

        Returns:
        - bool: `False` if the operation was canceled (the state is left untouched), `True` otherwise.

        Raises:
        - ConflictError: If the operation was canceled by a user.
        """
        if await self._is_server_canceled(server_id=server_id):
            return False

        try:
            await self._update_server_state(
                server_id=server_id,
                state=state,
                with_container_status=with_container_status
            )
        except NotFoundError:
            pass

        return True

    async def _restart_after_interrupted_upgrade(
        self,
        container_name: str
    ) -> None:
        """
        Starts the runtime container again after an upgrade that stopped before the upgrader changed any server files.
        Errors are logged, never raised: the upgrade error is the one to report.

        Parameters:
        - container_name: Runtime container name.

        Returns:
        - None.
        """
        try:
            await self.containers_client.container_start(
                container_name=container_name
            )
        except Exception:
            self.logger.exception(f'Error while starting container "{container_name}" after an interrupted upgrade:')

    @staticmethod
    def _get_host_ports() -> Set[int]:
        """
        Gets ports bound by any TCP/UDP socket on the host machine (IPv4 and IPv6). Reads the host network tables from
        "/proc" mounted into the backend container, falls back to the local ones when the backend runs directly on the
        host.

        Parameters:
        - None.

        Returns:
        - Set: Host port numbers.
        """
        proc_net_dir = Path(ContainerConstants.HOST_PROC_NET_DIR)

        if not proc_net_dir.is_dir():
            proc_net_dir = Path(ContainerConstants.LOCAL_PROC_NET_DIR)

        ports = set()

        for file_name in ContainerConstants.PROC_NET_SOCKET_FILES:
            try:
                lines = (proc_net_dir / file_name).read_text().splitlines()[1:]
            except FileNotFoundError:
                continue

            for line in lines:
                fields = line.split()

                if len(fields) > 1:
                    # The local address, "address:port" in hex.
                    ports.add(int(fields[1].rsplit(":", 1)[1], 16))

        return ports

    @staticmethod
    def _is_port_range_free(
        start_port: int,
        count: int,
        used_ports: Set[int]
    ) -> bool:
        """
        Checks whether every port in [start_port, start_port + count - 1] is not used.

        Parameters:
        - start_port: First port of the range to check.
        - count: Number of consecutive ports to check.
        - used_ports: Ports bound on the host, published by containers or reserved for other servers.

        Returns:
        - bool: True if all ports in the range are free, False otherwise.
        """
        return all(
            start_port + offset not in used_ports
            for offset in range(count)
        )

    async def _create_container_dir(
        self,
        container_name: str
    ) -> None:
        """
        Creates a server container directory.

        Parameters:
        - container_name: Name of the container.

        Returns:
        - None.
        """
        app_container_dir = path.join(self.app_containers_dir, container_name)

        await os.makedirs(
            name=app_container_dir,
            exist_ok=True
        )

    async def _remove_container_dir(
        self,
        container_name: str
    ) -> bool:
        """
        Removes an existing server container directory.

        Parameters:
        - container_name: Name of the container.

        Returns:
        - bool: False if it is still there because of an error.
        """
        app_container_dir = path.join(self.app_containers_dir, container_name)

        try:
            await rmtree(app_container_dir)
        except FileNotFoundError:
            pass
        except Exception:
            self.logger.exception(f'Error while removing files "{container_name}":')

            return False

        return True

    async def _verify_installation(
        self,
        container_name: str,
        installation_marker: str
    ) -> None:
        """
        Verifies that the installation was completed successfully.

        Parameters:
        - container_name: Name of the container.
        - installation_marker: File or directory that indicates a successful installation.

        Returns:
        - None.

        Raises:
        - RuntimeError: If the installation marker is not found.
        """
        app_container_dir = path.join(self.app_containers_dir, container_name)

        if not await os.path.exists(path.join(app_container_dir, installation_marker)):
            raise RuntimeError(f'Installation failed: "{installation_marker}" not found in "{app_container_dir}"')

    @staticmethod
    def _verify_exit_code(
        container_name: str,
        wait_result: Any
    ) -> None:
        """
        Verifies that a finished container exited successfully. Understands the Docker wait result ({"StatusCode": int})
        or a plain int exit code. If the result carries no exit code, nothing is checked.

        Parameters:
        - container_name: Name of the container.
        - wait_result: Result returned by the container wait call.

        Returns:
        - None.

        Raises:
        - RuntimeError: If the container exited with a non-zero code.
        """
        if isinstance(wait_result, dict):
            exit_code = wait_result.get("StatusCode")
        elif isinstance(wait_result, int):
            exit_code = wait_result
        else:
            exit_code = None

        if exit_code:
            raise RuntimeError(f'Container "{container_name}" exited with code {exit_code}')

    async def _read_steam_version(
        self,
        container_name: str,
        app_id: int
    ) -> str:
        """
        Reads the installed Steam build version from the app manifest file.

        Parameters:
        - container_name: Name of the container.
        - app_id: Steam application ID.

        Returns:
        - str: Steam build version string, or "Unknown" if it cannot be determined.
        """
        manifest_file = path.join(
            self.app_containers_dir,
            container_name,
            "steamapps",
            f"appmanifest_{app_id}.acf"
        )

        try:
            async with open(manifest_file, "r", encoding="utf-8") as f:
                content = await f.read()
        except FileNotFoundError:
            return "Unknown"

        match = self._STEAM_BUILD_ID_PATTERN.search(content)

        if not match:
            return "Unknown"

        return match.group(1)

    def _prepare_container_parameters(
        self,
        server_id: int,
        default_container_file: str,
        default_build_args: Dict[str, Any],
        default_environment: Dict[str, str],
        default_labels: Dict[str, str],
        default_container_kwargs: Dict[str, Any],
        is_steam_server: bool,
        volumes: Optional[Dict[str, Dict[str, str]]] = None,
        image_build_args: Optional[Dict[str, Any]] = None,
        image_labels: Optional[Dict[str, str]] = None,
        container_file: Optional[str] = None,
        container_environment: Optional[Dict[str, str]] = None,
        container_labels: Optional[Dict[str, str]] = None,
        image_kwargs: Optional[Dict[str, Any]] = None,
        container_kwargs: Optional[Dict[str, Any]] = None
    ) -> ContainerParameters:
        """
        Merges the values that every container of the server gets with the ones of the game. The values of the game
        replace the defaults.

        Parameters:
        - server_id: ID of the server.
        - default_container_file: Container file used when the game has no own one.
        - default_build_args: Image build arguments of this kind of container.
        - default_environment: Environment variables of this kind of container.
        - default_labels: Container labels of this kind of container.
        - default_container_kwargs: Keyword arguments for container create of this kind of container.
        - is_steam_server: Whether the server is installed via Steam.
        - volumes: Additional volume mappings {host_path: {'bind': container_path, 'mode': 'rw'}}.
        - image_build_args: Image build arguments.
        - image_labels: Image labels.
        - container_file: Container file to build, the default one when None.
        - container_environment: Container environment variables.
        - container_labels: Container labels.
        - image_kwargs: Additional keyword arguments for image build.
        - container_kwargs: Additional keyword arguments for container create.

        Returns:
        - ContainerParameters: Merged parameters.
        """
        host_container_dir = path.join(
            self.host_containers_dir,
            ContainerConstants.SERVER_RUNTIME_KEY.format(
                server_id=server_id
            )
        )

        return ContainerParameters(
            container_file=container_file if container_file is not None else default_container_file,
            build_args={
                **default_build_args,
                **(image_build_args or {})
            },
            image_labels={
                "managed_by": ContainerConstants.MANAGED_BY,
                **(image_labels or {})
            },
            image_kwargs=image_kwargs or {},
            volumes={
                host_container_dir: {
                    "bind": ContainerConstants.SERVER_ROOT,
                    "mode": "rw"
                },
                **(volumes or {})
            },
            environment={
                **default_environment,
                **(container_environment or {})
            },
            container_labels={
                **self._SERVER_LABELS,
                "managed_by": ContainerConstants.MANAGED_BY,
                **default_labels,
                **(container_labels or {})
            },
            container_kwargs={
                **default_container_kwargs,
                **({"security_opt": ["seccomp=unconfined"]} if is_steam_server else {}),
                **(container_kwargs or {})
            }
        )

    def _prepare_task_container_parameters(
        self,
        server_id: int,
        default_container_file: str,
        is_steam_server: bool,
        steam_app_id: Optional[int],
        volumes: Optional[Dict[str, Dict[str, str]]] = None,
        image_build_args: Optional[Dict[str, Any]] = None,
        image_labels: Optional[Dict[str, str]] = None,
        container_file: Optional[str] = None,
        container_environment: Optional[Dict[str, str]] = None,
        container_labels: Optional[Dict[str, str]] = None,
        image_kwargs: Optional[Dict[str, Any]] = None,
        container_kwargs: Optional[Dict[str, Any]] = None
    ) -> ContainerParameters:
        """
        Prepares the parameters of a container that changes the server files once and exits: the installer or the
        upgrader.

        Parameters:
        - server_id: ID of the server.
        - default_container_file: Container file used when the game has no own one.
        - is_steam_server: Whether the server is installed via Steam.
        - steam_app_id: Steam app ID, required if is_steam_server is True.
        - volumes: Additional volume mappings {host_path: {'bind': container_path, 'mode': 'rw'}}.
        - image_build_args: Image build arguments.
        - image_labels: Image labels.
        - container_file: Container file to build, the default one when None.
        - container_environment: Container environment variables.
        - container_labels: Container labels.
        - image_kwargs: Additional keyword arguments for image build.
        - container_kwargs: Additional keyword arguments for container create.

        Returns:
        - ContainerParameters: Merged parameters.

        Raises:
        - ValueError: If a Steam server has no `steam_app_id`.
        """
        if is_steam_server and steam_app_id is None:
            raise ValueError('The "steam_app_id" parameter is required if the value of "is_steam_server" is "True"')

        variables = {
            "SERVER_ROOT": ContainerConstants.SERVER_ROOT,
            "INSTALLATION_DIR": ContainerConstants.SERVER_INSTALLATION_DIR,
            **({"APP_ID": str(steam_app_id)} if is_steam_server else {})
        }

        return self._prepare_container_parameters(
            server_id=server_id,
            default_container_file=default_container_file,
            default_build_args=variables,
            default_environment=variables,
            default_labels={},
            # The container must run once: a restarted one would write to the server files again.
            default_container_kwargs={
                "restart_policy": "no"
            },
            is_steam_server=is_steam_server,
            volumes=volumes,
            image_build_args=image_build_args,
            image_labels=image_labels,
            container_file=container_file,
            container_environment=container_environment,
            container_labels=container_labels,
            image_kwargs=image_kwargs,
            container_kwargs=container_kwargs
        )

    async def _build_image(
        self,
        image_name: str,
        parameters: ContainerParameters
    ) -> None:
        """
        Builds the image of a container.

        Parameters:
        - image_name: Tag of the image.
        - parameters: :class:`ContainerParameters` of the container.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        await self.containers_client.image_build(
            context_path=self.build_dir,
            container_file=parameters.container_file,
            tag=image_name,
            build_args=parameters.build_args,
            labels=parameters.image_labels,
            **parameters.image_kwargs
        )

    async def _create_container(
        self,
        container_name: str,
        parameters: ContainerParameters,
        **kwargs: Any
    ) -> None:
        """
        Creates a container from the image with the same name.

        Parameters:
        - container_name: Name of the container and its image.
        - parameters: :class:`ContainerParameters` of the container.
        - **kwargs: Additional keyword arguments for container create.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        await self.containers_client.container_create(
            image=container_name,
            name=container_name,
            volumes=parameters.volumes,
            environment=parameters.environment,
            labels=parameters.container_labels,
            **kwargs,
            **parameters.container_kwargs
        )

    async def _run_task_container(
        self,
        server_id: int,
        container_name: str
    ) -> None:
        """
        Starts a container that changes the server files once and waits until it exits successfully.

        Parameters:
        - server_id: ID of the server.
        - container_name: Name of the container.

        Returns:
        - None.

        Raises:
        - ConflictError: If the operation was canceled by a user.
        - UnexpectedError: If the container failed, or if the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        await self.containers_client.container_start(
            container_name=container_name
        )

        wait_result = await self.containers_client.container_wait(
            container_name=container_name
        )

        if await self._is_server_canceled(server_id=server_id):
            raise ConflictError("Server {server_id} was canceled", server_id=server_id)

        self._verify_exit_code(
            container_name=container_name,
            wait_result=wait_result
        )

    async def _create_installer_container(
        self,
        server_id: int,
        installation_marker: str,
        is_steam_server: bool = False,
        steam_app_id: Optional[int] = None,
        volumes: Optional[Dict[str, Dict[str, str]]] = None,
        image_build_args: Optional[Dict[str, Any]] = None,
        image_labels: Optional[Dict[str, str]] = None,
        container_file: Optional[str] = None,
        container_environment: Optional[Dict[str, str]] = None,
        container_labels: Optional[Dict[str, str]] = None,
        image_kwargs: Optional[Dict[str, Any]] = None,
        container_kwargs: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Creates an installer container that downloads all the necessary server files.

        Parameters:
        - server_id: ID of the server.
        - installation_marker: File or directory that indicates a successful installation.
        - is_steam_server: Whether the server is installed via Steam.
        - steam_app_id: Steam app ID, required if is_steam_server is True.
        - volumes: Additional volume mappings {host_path: {'bind': container_path, 'mode': 'rw'}}.
        - image_build_args: Image build arguments.
        - image_labels: Image labels.
        - container_file: Container file to build.
        - container_environment: Container environment variables.
        - container_labels: Container labels.
        - image_kwargs: Additional keyword arguments for image build.
        - container_kwargs: Additional keyword arguments for container create.

        Returns:
        - None.

        Raises:
        - ValueError: If a Steam server has no `steam_app_id`.
        - ConflictError: If the operation was canceled by a user.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        installer_name = ContainerConstants.SERVER_INSTALLER_KEY.format(
            server_id=server_id
        )

        parameters = self._prepare_task_container_parameters(
            server_id=server_id,
            default_container_file=self._CONTAINER_INSTALLER_FILE,
            is_steam_server=is_steam_server,
            steam_app_id=steam_app_id,
            volumes=volumes,
            image_build_args=image_build_args,
            image_labels=image_labels,
            container_file=container_file,
            container_environment=container_environment,
            container_labels=container_labels,
            image_kwargs=image_kwargs,
            container_kwargs=container_kwargs
        )

        await self._cleanup_container_resources(
            container_name=installer_name
        )

        try:
            await self._update_server_state(
                server_id=server_id,
                state=ServerStateEnum.INSTALLATION
            )

            await self._create_container_dir(
                container_name=container_name
            )

            await self._build_image(
                image_name=installer_name,
                parameters=parameters
            )

            if await self._is_server_canceled(server_id=server_id):
                raise ConflictError("Server {server_id} was canceled", server_id=server_id)

            await self._create_container(
                container_name=installer_name,
                parameters=parameters
            )

            await self._run_task_container(
                server_id=server_id,
                container_name=installer_name
            )

            await self._verify_installation(
                container_name=container_name,
                installation_marker=installation_marker
            )

            if is_steam_server and steam_app_id is not None:
                version = await self._read_steam_version(
                    container_name=container_name,
                    app_id=steam_app_id
                )
            else:
                version = None

            await self._update_server_state(
                server_id=server_id,
                version=version
            )
        except Exception:
            await self._remove_container_dir(
                container_name=container_name
            )

            if not await self._mark_server_failed_unless_canceled(
                server_id=server_id,
                state=ServerStateEnum.INSTALL_FAILED
            ):
                return

            raise
        finally:
            await self._cleanup_container_resources(
                container_name=installer_name
            )

    async def _create_upgrader_container(
        self,
        server_id: int,
        version: str,
        is_steam_server: bool = False,
        steam_app_id: Optional[int] = None,
        volumes: Optional[Dict[str, Dict[str, str]]] = None,
        image_build_args: Optional[Dict[str, Any]] = None,
        image_labels: Optional[Dict[str, str]] = None,
        container_file: Optional[str] = None,
        container_environment: Optional[Dict[str, str]] = None,
        container_labels: Optional[Dict[str, str]] = None,
        image_kwargs: Optional[Dict[str, Any]] = None,
        container_kwargs: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Creates an upgrader container that upgrades existing server. The server is started again after the upgrade only
        if it was running before it. If the upgrade fails or is canceled before the upgrader container starts (server
        files are untouched), a server that was running is started again; once the upgrader has started, a failed or
        canceled upgrade leaves the server stopped, because its files may be partly upgraded. The new version is written
        only together with the INSTALLED state.

        Parameters:
        - server_id: ID of the server.
        - version: Server version.
        - is_steam_server: Whether the server is installed via Steam.
        - steam_app_id: Steam app ID, required if is_steam_server is True.
        - volumes: Additional volume mappings {host_path: {'bind': container_path, 'mode': 'rw'}}.
        - image_build_args: Image build arguments.
        - image_labels: Image labels.
        - container_file: Container file to build.
        - container_environment: Container environment variables.
        - container_labels: Container labels.
        - image_kwargs: Additional keyword arguments for image build.
        - container_kwargs: Additional keyword arguments for container create.

        Returns:
        - None.

        Raises:
        - ValueError: If a Steam server has no `steam_app_id`.
        - ConflictError: If the operation was canceled by a user.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        upgrader_name = ContainerConstants.SERVER_UPGRADER_KEY.format(
            server_id=server_id
        )

        parameters = self._prepare_task_container_parameters(
            server_id=server_id,
            default_container_file=self._CONTAINER_UPGRADER_FILE,
            is_steam_server=is_steam_server,
            steam_app_id=steam_app_id,
            volumes=volumes,
            image_build_args=image_build_args,
            image_labels=image_labels,
            container_file=container_file,
            container_environment=container_environment,
            container_labels=container_labels,
            image_kwargs=image_kwargs,
            container_kwargs=container_kwargs
        )

        await self._cleanup_container_resources(
            container_name=upgrader_name
        )

        was_running = False
        upgrader_started = False

        try:
            status = await self.containers_client.container_status(
                container_name=container_name
            )

            was_running = status.running

            if was_running:
                await self.containers_client.container_stop(
                    container_name=container_name
                )

            await self._update_server_state(
                server_id=server_id,
                state=ServerStateEnum.UPGRADING,
                with_container_status=True
            )

            await self._build_image(
                image_name=upgrader_name,
                parameters=parameters
            )

            if await self._is_server_canceled(server_id=server_id):
                raise ConflictError("Server {server_id} was canceled", server_id=server_id)

            await self._create_container(
                container_name=upgrader_name,
                parameters=parameters
            )

            # Before the start: from here on the server files may be changed.
            upgrader_started = True

            await self._run_task_container(
                server_id=server_id,
                container_name=upgrader_name
            )

            if was_running:
                await self.containers_client.container_start(
                    container_name=container_name
                )

            if is_steam_server and steam_app_id is not None:
                installed_version = await self._read_steam_version(
                    container_name=container_name,
                    app_id=steam_app_id
                )
            else:
                installed_version = version

            await self._update_server_state(
                server_id=server_id,
                state=ServerStateEnum.INSTALLED,
                version=installed_version,
                with_container_status=True
            )
        except CancelledError:
            # `except Exception` does not catch a cancel, and the server must not stay stopped after it.
            if was_running and not upgrader_started:
                await self._restart_after_interrupted_upgrade(
                    container_name=container_name
                )

            raise
        except Exception:
            restarted = was_running and not upgrader_started

            if restarted:
                await self._restart_after_interrupted_upgrade(
                    container_name=container_name
                )

            if not await self._mark_server_failed_unless_canceled(
                server_id=server_id,
                state=ServerStateEnum.UPGRADE_FAILED,
                with_container_status=restarted
            ):
                return

            raise
        finally:
            if upgrader_started:
                await self._cleanup_upgrader_resources(
                    container_name=upgrader_name
                )
            else:
                await self._cleanup_container_resources(
                    container_name=upgrader_name
                )

    async def _create_runtime_container(
        self,
        server_id: int,
        ports: Dict[Union[int, str], Union[int, str]],
        is_steam_server: bool = False,
        volumes: Optional[Dict[str, Dict[str, str]]] = None,
        image_build_args: Optional[Dict[str, Any]] = None,
        image_labels: Optional[Dict[str, str]] = None,
        container_file: Optional[str] = None,
        container_environment: Optional[Dict[str, str]] = None,
        container_labels: Optional[Dict[str, str]] = None,
        image_kwargs: Optional[Dict[str, Any]] = None,
        container_kwargs: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Creates a runtime container that starts the server.

        Parameters:
        - server_id: ID of the server.
        - ports: Container ports.
        - is_steam_server: Whether the server is installed via Steam.
        - volumes: Additional volume mappings {host_path: {'bind': container_path, 'mode': 'rw'}}.
        - image_build_args: Image build arguments.
        - image_labels: Image labels.
        - container_file: Container file to build.
        - container_environment: Container environment variables.
        - container_labels: Container labels.
        - image_kwargs: Additional keyword arguments for image build.
        - container_kwargs: Additional keyword arguments for container create.

        Returns:
        - None.

        Raises:
        - ConflictError: If the operation was canceled by a user.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        published_ports = sorted({int(port) for port in ports.values()})

        parameters = self._prepare_container_parameters(
            server_id=server_id,
            default_container_file=self._CONTAINER_RUNTIME_FILE,
            default_build_args={
                "SERVER_ROOT": ContainerConstants.SERVER_ROOT
            },
            default_environment={
                "SERVER_ROOT": ContainerConstants.SERVER_ROOT,
                "SERVER_FIFO": ContainerConstants.SERVER_FIFO
            },
            default_labels={
                ContainerConstants.PORTS_LABEL: ",".join(str(port) for port in published_ports)
            },
            default_container_kwargs={
                "network_mode": ContainerConstants.NETWORK_MODE.format(environment=self.app_environment),
                "stdin_open": True,
                "stop_grace_period": self._RUNTIME_STOP_TIMEOUT_SECONDS,
                "restart_policy": "unless-stopped"
            },
            is_steam_server=is_steam_server,
            volumes=volumes,
            image_build_args=image_build_args,
            image_labels=image_labels,
            container_file=container_file,
            container_environment=container_environment,
            container_labels=container_labels,
            image_kwargs=image_kwargs,
            container_kwargs=container_kwargs
        )

        if await self._is_server_canceled(server_id=server_id):
            return

        await self._cleanup_container_resources(
            container_name=container_name
        )

        try:
            await self._build_image(
                image_name=container_name,
                parameters=parameters
            )

            await self._create_container(
                container_name=container_name,
                parameters=parameters,
                ports=ports
            )

            await self.containers_client.container_start(
                container_name=container_name
            )

            await self._update_server_state(
                server_id=server_id,
                state=ServerStateEnum.INSTALLED
            )
        except Exception:
            await self._cleanup_container_resources(
                container_name=container_name
            )

            await self._remove_container_dir(
                container_name=container_name
            )

            if not await self._mark_server_failed_unless_canceled(
                server_id=server_id,
                state=ServerStateEnum.INSTALL_FAILED
            ):
                return

            raise

    async def _get_used_ports(self) -> Set[int]:
        """
        Gets ports that can not be handed out: bound on the host, published by containers or already reserved. Must be
        called under "_ports_lock".

        Parameters:
        - None.

        Returns:
        - Set: Used port numbers.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        published_ports = await self.containers_client.containers_get_used_ports(
            ports_label=ContainerConstants.PORTS_LABEL
        )

        return published_ports.union(self._get_host_ports(), *self._reserved_ports.values())

    async def release_ports(
        self,
        server_id: int
    ) -> None:
        """
        Releases ports reserved for the server. Should be called by the game service once the runtime container was
        created (its ports are then published by Docker) or the creation failed.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.
        """
        async with self._ports_lock:
            self._reserved_ports.pop(server_id, None)

    @overload
    async def reserve_ports(
        self,
        server_id: int,
        count: Literal[1],
        max_attempts: int = 1000
    ) -> int:
        ...

    @overload
    async def reserve_ports(
        self,
        server_id: int,
        count: int,
        max_attempts: int = 1000
    ) -> List[int]:
        ...

    async def reserve_ports(
        self,
        server_id: int,
        count: int,
        max_attempts: int = 1000
    ) -> Union[int, List[int]]:
        """
        Reserves a contiguous range of available ports that are free on both TCP and UDP for the server. The reservation
        must be released with "release_ports".

        Parameters:
        - server_id: Server ID the ports are reserved for.
        - count: Number of consecutive ports required.
        - max_attempts: Maximum number of candidate ports to try before giving up.

        Returns:
        - int: Reserved port number if `count` is 1.
        - List: Reserved port numbers in ascending order otherwise.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - RuntimeError: If no free ports are found.
        - ValueError: If `count` is less than 1.
        """
        if count < 1:
            raise ValueError(f'The "count" parameter must be at least 1, got {count}')

        async with self._ports_lock:
            used_ports = await self._get_used_ports()

            for _ in range(max_attempts):
                with socket(AF_INET, SOCK_STREAM) as sock:
                    # With port 0 the system picks a free one.
                    sock.bind(('', 0))
                    candidate = int(sock.getsockname()[1])

                if candidate + count - 1 > 65535:
                    continue

                if self._is_port_range_free(candidate, count, used_ports):
                    ports = list(range(candidate, candidate + count))
                    self._reserved_ports.setdefault(server_id, set()).update(ports)

                    return ports[0] if count == 1 else ports

        raise RuntimeError(f"Could not find {count} consecutive available ports after {max_attempts} attempts")

    @staticmethod
    def generate_random_key(
        length: int = 32
    ) -> str:
        """
        Generates a random key.

        Parameters:
        - length: Length of the key. Defaults to 32.

        Returns:
        - str: Random cluster key string.
        """
        alphabet = ascii_letters + digits
        return ''.join(choice(alphabet) for _ in range(length))

    @abstractmethod
    async def create(
        self,
        server_id: int,
        version: str,
        download_link: Optional[str]
    ) -> None:
        """
        Installs a server and starts it. It runs in the queue, so an error is not raised but logged, and the server gets
        the state :attr:`ServerStateEnum.INSTALL_FAILED`. The ports are reserved until the runtime container publishes
        them.

        Parameters:
        - server_id: ID of the server.
        - version: Version of the game, one of the versions of the loader.
        - download_link: Address of the server files, see :meth:`AbstractLoader.get_download_link`.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def upgrade(
        self,
        server_id: int,
        version: str,
        download_link: Optional[str]
    ) -> None:
        """
        Installs another version into an existing server. It runs in the queue, so an error is not raised but logged,
        and the server gets the state :attr:`ServerStateEnum.UPGRADE_FAILED`.

        Parameters:
        - server_id: ID of the server.
        - version: Version of the game, one of the versions of the loader.
        - download_link: Address of the server files, see :meth:`AbstractLoader.get_download_link`.

        Returns:
        - None.
        """
        ...

    async def _remove_server_resources(
        self,
        server_id: int
    ) -> bool:
        """
        Removes a server container together with its installer and upgrader containers, images and files. The files are
        kept while one of the containers is still there: it may be using them.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - bool: False if a container or the files could not be removed.
        """
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        installer_name = ContainerConstants.SERVER_INSTALLER_KEY.format(
            server_id=server_id
        )

        upgrader_name = ContainerConstants.SERVER_UPGRADER_KEY.format(
            server_id=server_id
        )

        are_containers_removed = True

        for name in (
            installer_name,
            upgrader_name,
            container_name
        ):
            if not await self._remove_container(container_name=name):
                are_containers_removed = False
                continue

            await self._remove_image(
                image_name=name
            )

        if not are_containers_removed:
            return False

        return await self._remove_container_dir(
            container_name=container_name
        )

    async def delete(
        self,
        server_id: int
    ) -> None:
        """
        Deletes an existing server container together with its installer and upgrader containers, images and files.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If a container or the files could not be removed.
        """
        if not await self._remove_server_resources(server_id=server_id):
            raise UnexpectedError("Error while deleting server {server_id}", server_id=server_id)

    async def cancel(
        self,
        server_id: int,
        state: ServerStateEnum
    ) -> None:
        """
        Cancels a running install or upgrade. The canceled state is written first, so the running job sees it and does
        not mark the server as failed. Install: everything is removed (containers, images, files). Upgrade: only the
        upgrader is removed and server files are kept; the canceled upgrade task has already started the server again if
        it was running and the upgrader had not started yet.

        Parameters:
        - server_id: ID of the server.
        - state: INSTALL_CANCELED or UPGRADE_CANCELED.

        Returns:
        - None.

        Raises:
        - ValueError: If the state is not one of the canceled ones.
        """
        if state == ServerStateEnum.INSTALL_CANCELED:
            await self._update_server_state(
                server_id=server_id,
                state=state
            )

            await self._remove_server_resources(
                server_id=server_id
            )
        elif state == ServerStateEnum.UPGRADE_CANCELED:
            await self._update_server_state(
                server_id=server_id,
                state=state,
                with_container_status=True
            )

            upgrader_name = ContainerConstants.SERVER_UPGRADER_KEY.format(
                server_id=server_id
            )

            await self._cleanup_upgrader_resources(
                container_name=upgrader_name
            )
        else:
            raise ValueError(f'Unsupported cancel state "{state}"')