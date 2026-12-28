#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional, Any, AsyncGenerator, Union, Set

from application.clients.containers.shared import (
    ContainerLog,
    ContainerReference,
    ContainerStatus
)


class AbstractContainersClient(ABC):
    """
    Abstract client for managing container engines such as Docker, Podman, containerd and other OCI-compatible runtimes.
    Provides operations for working with containers, images and builds: starting, stopping, building and so on.
    """

    @abstractmethod
    async def initialize(self) -> None:
        """
        Open the client session to the container engine and prepare the client for use. Should be called on application
        startup if the client isn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def close(self) -> None:
        """
        Close the client session to the container engine and free all underlying resources. Should be called on
        application shutdown if the client wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def image_build(
        self,
        context_path: Path,
        tag: str,
        container_file: Optional[str] = None,
        build_args: Optional[Dict[str, Any]] = None,
        labels: Optional[Dict[str, str]] = None,
        **kwargs: Any
    ) -> str:
        """
        Builds the image from containerfile.

        Parameters:
        - context_path: Path to build context.
        - tag: Image tag.
        - container_file: Container file to build.
        - build_args: Build arguments.
        - labels: Image labels.
        - **kwargs: Keyword arguments.

        Returns:
        - str: Built image ID or tag.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        ...

    @abstractmethod
    async def image_remove(
        self,
        image: str,
        force: bool = False,
        no_prune: bool = False
    ) -> None:
        """
        Removes the image.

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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
    async def container_list(
        self,
        all_containers: bool = False,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[ContainerReference]:
        """
        Lists containers.

        Parameters:
        - all_containers: Get all the containers.
        - filters: Filters to apply.

        Returns:
        - List: :class:`ContainerReference` objects.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
    async def container_wait(
        self,
        container_name: str
    ) -> Dict[str, Any]:
        """
        Waits until a container has finished.

        Parameters:
        - container_name: Name of the container.

        Returns:
        - Dict: Wait result.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        ...

    @abstractmethod
    async def container_logs(
        self,
        container_name: str,
        tail: int = 300,
        timestamps: bool = False
    ) -> List[ContainerLog]:
        """
        Gets the latest log lines of a container.

        Parameters:
        - container_name: Name of the container.
        - tail: Number of lines from end.
        - timestamps: Show timestamps.

        Returns:
        - List: :class:`ContainerLog` objects.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        ...

    @abstractmethod
    def container_stream_logs(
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
        - timestamps: Show timestamps.
        - since_nanoseconds: Only logs since this time (nanoseconds since epoch).

        Returns:
        - AsyncGenerator: :class:`ContainerLog`.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist.
        """
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...