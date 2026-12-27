#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
from typing import Awaitable, Dict, List, Optional, Set

from aioshutil import rmtree
from aiofiles import os

from domain.exceptions import (
    NotFoundError,
    ConflictError
)
from domain.enums import ServerStateEnum
from domain.repositories import AbstractSettingsRepository
from application.contracts.loggers import AbstractLogger
from application.contracts.queues import AbstractQueue
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.clients import AbstractCacheClient
from application.contracts.clients import AbstractContainersClient
from application.contracts.services import (
    AbstractSettingsService,
    AbstractServersService,
    AbstractUsersService
)
from application.contracts.mappers import AbstractSettingsServiceMapper
from application.clients.caches.shared import CacheConstants
from application.clients.containers.shared import ContainerConstants
from application.shared import gather_in_batches
from application.dtos import (
    SettingsDto,
    SettingsUpdateDto,
    ServersGetPageDto
)


class SettingsService(AbstractSettingsService):
    """
    Settings of the users and the cleanup of the host, see :class:`AbstractSettingsService`.
    """
    cache_client: AbstractCacheClient
    settings_repository: AbstractSettingsRepository
    settings_mapper: AbstractSettingsServiceMapper
    containers_client: AbstractContainersClient
    servers_service: AbstractServersService
    users_service: AbstractUsersService
    connections_manager: AbstractConnectionsManager
    queue: AbstractQueue
    logger: AbstractLogger
    app_containers_dir: Path

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        settings_repository: AbstractSettingsRepository,
        settings_mapper: AbstractSettingsServiceMapper,
        containers_client: AbstractContainersClient,
        servers_service: AbstractServersService,
        users_service: AbstractUsersService,
        connections_manager: AbstractConnectionsManager,
        queue: AbstractQueue,
        logger: AbstractLogger,
        app_containers_dir: Path
    ):
        self.cache_client = cache_client
        self.settings_repository = settings_repository
        self.settings_mapper = settings_mapper
        self.containers_client = containers_client
        self.servers_service = servers_service
        self.users_service = users_service
        self.connections_manager = connections_manager
        self.queue = queue
        self.logger = logger
        self.app_containers_dir = app_containers_dir

    async def _get_all_servers(self) -> List:
        """
        Gets all servers by walking through all pages.

        Parameters:
        - None.

        Returns:
        - List: List of servers.

        Raises:
        - ValidationError: If a value is not valid.
        """
        servers = []
        current_page = 1
        total_pages = 1

        while current_page <= total_pages:
            servers_page_dto = ServersGetPageDto(
                page=current_page,
                limit=100
            )

            try:
                servers_page = await self.servers_service.get_page(
                    dto=servers_page_dto
                )
            except NotFoundError:
                break

            servers.extend(servers_page.servers)

            total_pages = servers_page.pages
            current_page += 1

        return servers

    async def _run_cleanup_step(
        self,
        description: str,
        step: Awaitable
    ) -> None:
        """
        Runs a single cleanup step so that its failure does not interrupt the following ones.

        Parameters:
        - description: Step description used in the error log.
        - step: Awaitable to run.

        Returns:
        - None.
        """
        try:
            await step
        except Exception:
            self.logger.exception(f'Error during cleanup ({description}):')

    async def _inspect_container(
        self,
        container
    ) -> Optional[Dict]:
        """
        Inspects a container. Returns None if the container cannot be inspected (for example, it was removed in the
        meantime).

        Parameters:
        - container: Reference to the container, as `container_list` returns it.

        Returns:
        - Optional[Dict]: Container inspect data or None.
        """
        try:
            return await container.show()
        except Exception:
            self.logger.exception("Error while inspecting container:")
            return None

    async def _remove_unused_containers(
        self,
        protected: Set[str]
    ) -> None:
        """
        Removes all managed server containers except the protected ones.

        Parameters:
        - protected: Set of container names to protect from removal.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        containers = await self.containers_client.container_list(
            all_containers=True,
            filters={
                "label": [
                    f"managed_by={ContainerConstants.MANAGED_BY}",
                    "cobalt_server=true"
                ]
            }
        )

        inspects = await gather_in_batches(
            awaitables=[self._inspect_container(container) for container in containers]
        )

        for container, inspect in zip(containers, inspects):
            if inspect is None:
                continue

            name = inspect.get("Name", "").lstrip("/")

            if name in protected:
                continue

            try:
                await container.delete(force=True)
            except Exception:
                self.logger.exception(f'Error while removing container "{name}":')

    async def _remove_unused_directories(
        self,
        protected: Set[str]
    ) -> None:
        """
        Removes all server directories except the protected ones.

        Parameters:
        - protected: Set of directory names to protect from removal.

        Returns:
        - None.
        """
        container_dir = await os.scandir(self.app_containers_dir)

        for directory in container_dir:
            if directory.name in protected:
                continue

            if await os.path.isdir(directory.path):
                try:
                    await rmtree(directory.path)
                except Exception:
                    self.logger.exception(f'Error removing folder "{directory.path}":')

    async def _cleanup_containers(
        self,
        protected_names: List[str]
    ) -> None:
        """
        Performs the cleanup of unused containers, images, volumes and directories. Every step runs independently: a
        failure in one does not stop the others.

        Parameters:
        - protected_names: List of container names to protect from removal.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        protected = set(protected_names)

        await self._run_cleanup_step(
            description="containers",
            step=self._remove_unused_containers(protected)
        )

        await self._run_cleanup_step(
            description="images",
            step=self.containers_client.image_prune(
                filters={
                    "label": [
                        f"managed_by={ContainerConstants.MANAGED_BY}"
                    ],
                    "dangling": [
                        "false"
                    ]
                }
            )
        )

        await self._run_cleanup_step(
            description="volumes",
            step=self.containers_client.volume_prune(
                filters={
                    "label": [
                        f"managed_by={ContainerConstants.MANAGED_BY}"
                    ],
                    "all": [
                        "true"
                    ]
                }
            )
        )

        await self._run_cleanup_step(
            description="builder cache",
            step=self.containers_client.builder_prune(
                all_cache=True
            )
        )

        await self._run_cleanup_step(
            description="directories",
            step=self._remove_unused_directories(protected)
        )

    async def update_one(
        self,
        user_id: int,
        dto: SettingsUpdateDto
    ) -> SettingsDto:
        """
        Changes the settings of a user.

        Parameters:
        - user_id: ID of the user.
        - dto: :class:`SettingsUpdateDto` with the changed values.

        Returns:
        - SettingsDto: :class:`SettingsDto` after the change.

        Raises:
        - NotFoundError: If the user does not exist, or if the user has no settings.
        """
        previous_user = await self.users_service.get_one_by_id(
            user_id=user_id
        )

        mapped_entity = self.settings_mapper.update_dto_to_entity(
            dto=dto
        )

        updated_entity = await self.settings_repository.update_one(
            user_id=user_id,
            entity=mapped_entity
        )

        if not updated_entity:
            raise NotFoundError("Settings for user with ID {user_id} not found", user_id=user_id)

        await self.cache_client.invalidate(
            tags=[
                self.cache_client.format_key(
                    template=CacheConstants.USERS_USER_TAG_KEY,
                    user_id=user_id
                )
            ],
            version_keys=[
                CacheConstants.USERS_VERSION_KEY
            ]
        )

        if previous_user.settings.language.value != updated_entity.language.value:
            await self.connections_manager.reconnect_user(
                user_id=user_id
            )

        return self.settings_mapper.entity_to_dto(
            entity=updated_entity
        )

    async def clear_cache(self) -> None:
        """
        Clears application cached data. Sessions are stored next to it and stay valid.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        await self.cache_client.clear(
            kept_prefixes=[
                CacheConstants.SESSION_KEYS_PREFIX
            ],
            raise_on_error=True
        )

    async def clear_containers(self) -> None:
        """
        Removes the containers, images and directories that belong to no server.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If a server is being installed, or if a server is being upgraded.
        """
        servers = await self._get_all_servers()

        installing = any(
            server.state in (ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION)
            for server in servers
        )

        if installing:
            raise ConflictError("Cannot clear containers while servers are being created")

        upgrading = any(
            server.state == ServerStateEnum.UPGRADING
            for server in servers
        )

        if upgrading:
            raise ConflictError("Cannot clear containers while servers are being upgraded")

        server_container_names = [
            ContainerConstants.SERVER_RUNTIME_KEY.format(
                server_id=server.id
            )
            for server in servers
        ]

        await self.queue.enqueue(
            self._cleanup_containers,
            protected_names=server_container_names
        )