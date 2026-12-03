#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import Dict, Tuple, List, Optional

from domain.entities import ServerEntity
from domain.enums import ServerStateEnum
from domain.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)
from domain.repositories import AbstractServersRepository
from application.contracts.loggers import AbstractLogger
from application.contracts.queues import AbstractQueue
from application.contracts.clients import AbstractCacheClient
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.services import (
    AbstractServersService,
    AbstractGamesService,
    AbstractLoadersService
)
from application.contracts.mappers import AbstractServersServiceMapper
from application.contracts.databases import AbstractTransactionsManager
from application.contracts.games import (
    AbstractGameModule,
    AbstractLoader
)
from application.clients.caches.shared import CacheConstants
from application.clients.containers.shared import ContainerConstants
from application.managers.connections.shared import RoomsConstants
from application.queues.shared import QueueConstants
from application.dtos import (
    ServerDto,
    ServersGetPageDto,
    ServersPageDto,
    ServerCreateDto,
    ServerUpdateDto,
    ServerUpgradeDto,
    ServerExecuteDto,
    ServerStatusDto
)
from domain.value_objects import ServerCommand, Batch


class ServersService(AbstractServersService):
    """
    Servers service.
    """
    cache_client: AbstractCacheClient
    connections_manager: AbstractConnectionsManager
    servers_repository: AbstractServersRepository
    servers_mapper: AbstractServersServiceMapper
    games_service: AbstractGamesService
    loaders_service: AbstractLoadersService
    transactions_manager: AbstractTransactionsManager
    queue: AbstractQueue
    logger: AbstractLogger
    game_modules: Dict[str, AbstractGameModule]

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        connections_manager: AbstractConnectionsManager,
        servers_repository: AbstractServersRepository,
        servers_mapper: AbstractServersServiceMapper,
        games_service: AbstractGamesService,
        loaders_service: AbstractLoadersService,
        transactions_manager: AbstractTransactionsManager,
        queue: AbstractQueue,
        logger: AbstractLogger,
        game_modules: Dict[str, AbstractGameModule]
    ):
        self.cache_client = cache_client
        self.connections_manager = connections_manager
        self.servers_repository = servers_repository
        self.servers_mapper = servers_mapper
        self.games_service = games_service
        self.loaders_service = loaders_service
        self.transactions_manager = transactions_manager
        self.queue = queue
        self.logger = logger
        self.game_modules = game_modules

    def _get_server_data(
        self,
        server: ServerEntity
    ) -> Tuple[AbstractGameModule, AbstractLoader]:
        """
        Gets a server game module and loader.

        Parameters:
        - server: ServerEntity object.

        Returns:
        - Tuple: AbstractGameModule and AbstractLoader objects.

        Raises:
        - NotFoundError: If the game module or the loader is not enabled.
        """
        return self._get_game_loader(
            game_name=server.game.name.value,
            loader_name=server.loader.name.value
        )

    def _get_game_loader(
        self,
        game_name: str,
        loader_name: str
    ) -> Tuple[AbstractGameModule, AbstractLoader]:
        """
        Gets a game module and its loader by names.

        Parameters:
        - game_name: Game name.
        - loader_name: Loader name.

        Returns:
        - Tuple: AbstractGameModule and AbstractLoader objects.

        Raises:
        - NotFoundError: If the game module or the loader is not enabled.
        """
        game_module = self.game_modules.get(game_name)

        if not game_module:
            raise NotFoundError('Game "{name}" not found', name=game_name)

        loader = game_module.loaders.get(loader_name)

        if not loader:
            raise NotFoundError('Loader "{name}" not found', name=loader_name)

        return game_module, loader

    async def _get_download_link(
        self,
        loader: AbstractLoader,
        version: str
    ) -> Optional[str]:
        """
        Gets the download link of a loader version.

        Called before any database transaction is opened: it is a network request and must not
        hold a pooled connection while it waits.

        Parameters:
        - loader: AbstractLoader object.
        - version: Loader version.

        Returns:
        - Optional[str]: Download link, or None if the loader does not provide one.
        """
        try:
            return await loader.get_download_link(
                version=version
            )
        except NotImplementedError:
            return None

    async def _get_server_module(
        self,
        server_id: int
    ) -> AbstractGameModule:
        """
        Gets a server game module.

        Parameters:
        - server_id: Server ID.

        Returns:
        - AbstractGameModule: AbstractGameModule object.
        """
        server = await self.get_one_by_id(
            server_id=server_id
        )

        if not server:
            raise NotFoundError("Server {server_id} not found", server_id=server_id)

        game_module = self.game_modules.get(server.game.name)

        if not game_module:
            raise NotFoundError('Game "{name}" not found', name=server.game.name)

        return game_module

    def _get_server_tags(
        self,
        server: ServerDto
    ) -> List[str]:
        """
        Returns the cache tags of a server: its game's (the server embeds its game and loader).

        Parameters:
        - server: ServerDto object.

        Returns:
        - List[str]: Tag keys.
        """
        return [
            self.cache_client.format_key(
                template=CacheConstants.SERVERS_GAME_TAG_KEY,
                game_id=server.game.id
            )
        ]

    async def _invalidate_servers(
        self,
        server_ids: List[int],
        with_attributes: bool = False
    ) -> None:
        """
        Drops the cached servers and all servers pages; with `with_attributes` also every cached attribute and
        attributes page of these servers (when the servers are deleted).

        Parameters:
        - server_ids: Server IDs.
        - with_attributes: Whether to drop the servers' attributes too.

        Returns:
        - None.
        """
        tags = []
        version_keys = [CacheConstants.SERVERS_VERSION_KEY]

        if with_attributes:
            for server_id in server_ids:
                tags.append(
                    self.cache_client.format_key(
                        template=CacheConstants.ATTRIBUTES_SERVER_TAG_KEY,
                        server_id=server_id
                    )
                )

                version_keys.append(
                    self.cache_client.format_key(
                        template=CacheConstants.ATTRIBUTES_VERSION_KEY,
                        server_id=server_id
                    )
                )

        await self.cache_client.invalidate(
            keys=[
                self.cache_client.format_key(
                    template=CacheConstants.SERVERS_ITEM_BY_ID_KEY,
                    server_id=server_id
                )
                for server_id in server_ids
            ],
            tags=tags,
            version_keys=version_keys
        )

    async def get_page(
        self,
        dto: ServersGetPageDto
    ) -> ServersPageDto:
        """
        Gets a page of servers.

        Parameters:
        - dto: ServersGetPageDto object.

        Returns:
        - ServersPageDto: ServersPageDto object.

        Raises:
        - NotFoundError: If the page is empty.
        """
        cache_entry = await self.cache_client.get_page(
            key_template=CacheConstants.SERVERS_PAGE_KEY,
            key_values={
                "page": dto.page,
                "search": dto.search,
                "sort_field": dto.sort_field,
                "sort_direction": dto.sort_direction,
                "limit": dto.limit
            },
            version_key=CacheConstants.SERVERS_VERSION_KEY,
            dto_type=ServersPageDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        mapped_entity = self.servers_mapper.get_page_dto_to_entity(
            dto=dto
        )

        received_entity = await self.servers_repository.get_page(
            entity=mapped_entity
        )

        if not received_entity.servers:
            raise NotFoundError("Servers not found")

        mapped_dto = self.servers_mapper.page_entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_page(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR
        )

        return mapped_dto

    async def get_one_by_id(
        self,
        server_id: int
    ) -> ServerDto:
        """
        Gets an existing server by ID.

        Parameters:
        - server_id: Server ID.

        Returns:
        - ServerDto: ServerDto object.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.SERVERS_ITEM_BY_ID_KEY,
                server_id=server_id
            ),
            version_key=CacheConstants.SERVERS_VERSION_KEY,
            dto_type=ServerDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.servers_repository.get_one_by_id(
            server_id=server_id
        )

        if not received_entity:
            raise NotFoundError("Server {server_id} not found", server_id=server_id)

        mapped_dto = self.servers_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_server_tags(
                server=mapped_dto
            )
        )

        return mapped_dto

    async def create_one(
        self,
        dto: ServerCreateDto
    ) -> ServerDto:
        """
        Creates a new server.

        Parameters:
        - dto: ServerCreateDto object.

        Returns:
        - ServerDto: ServerDto object.
        """
        received_entity = await self.loaders_service.get_one_by_id(
            game_id=dto.game_id,
            loader_id=dto.loader_id
        )

        if dto.version not in received_entity.versions:
            raise NotFoundError('Version "{version}" not found', version=dto.version)

        received_game = await self.games_service.get_one_by_id(
            game_id=dto.game_id
        )

        game_module, loader = self._get_game_loader(
            game_name=received_game.name,
            loader_name=received_entity.name
        )

        download_link = await self._get_download_link(
            loader=loader,
            version=dto.version
        )

        mapped_entity = self.servers_mapper.create_dto_to_entity(
            dto=dto
        )

        async with self.transactions_manager as transaction:
            created_entity = await self.servers_repository.create_one(
                entity=mapped_entity,
                session=transaction.session
            )

        await self.cache_client.invalidate(
            version_keys=[
                CacheConstants.SERVERS_VERSION_KEY
            ]
        )

        await self.queue.enqueue(
            loader.servers_service.create,
            task_key=QueueConstants.SERVER_TASK_KEY.format(
                server_id=created_entity.id
            ),
            server_id=created_entity.id,
            version=created_entity.version.value,
            download_link=download_link
        )

        return self.servers_mapper.entity_to_dto(
            entity=created_entity
        )

    async def upgrade_one(
        self,
        server_id: int,
        dto: ServerUpgradeDto
    ) -> None:
        """
        Upgrades an existing server.

        Parameters:
        - server_id: Server ID.
        - dto: ServerUpgradeDto object.

        Returns:
        - None.
        """
        received_entity = await self.get_one_by_id(
            server_id=server_id
        )

        if received_entity.state in (ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION):
            raise ConflictError("Server {server_id} is still being installed", server_id=server_id)

        if received_entity.state == ServerStateEnum.UPGRADING:
            raise ConflictError("Server {server_id} is already being upgraded", server_id=server_id)

        available_versions = received_entity.loader.versions

        if len(available_versions) == 1 and available_versions[0].lower() == "latest":
            if dto.version != available_versions[0]:
                raise NotFoundError('Version "{version}" not found', version=dto.version)
        else:
            if dto.version not in available_versions:
                raise NotFoundError('Version "{version}" not found', version=dto.version)

            if dto.version == received_entity.version:
                raise ConflictError('Server is already on version "{version}"', version=received_entity.version)

            if received_entity.version in available_versions:
                current_index = available_versions.index(received_entity.version)
            else:
                current_index = len(available_versions)

            new_index = available_versions.index(dto.version)

            if new_index >= current_index:
                raise ConflictError(
                    'Version "{version}" is not newer than the current version "{current_version}"',
                    version=dto.version,
                    current_version=received_entity.version
                )

        game_module, loader = self._get_game_loader(
            game_name=received_entity.game.name,
            loader_name=received_entity.loader.name
        )

        download_link = await self._get_download_link(
            loader=loader,
            version=dto.version
        )

        mapped_entity = self.servers_mapper.upgrade_dto_to_update_entity(
            server_id=server_id,
            dto=dto
        )

        async with self.transactions_manager as transaction:
            updated_entity = await self.servers_repository.update_one(
                entity=mapped_entity,
                session=transaction.session
            )

        await self._invalidate_servers(
            server_ids=[server_id]
        )

        await self.queue.enqueue(
            loader.servers_service.upgrade,
            task_key=QueueConstants.SERVER_TASK_KEY.format(
                server_id=updated_entity.id
            ),
            server_id=updated_entity.id,
            version=updated_entity.version.value,
            download_link=download_link
        )

    async def update_one(
        self,
        server_id: int,
        dto: ServerUpdateDto
    ) -> ServerDto:
        """
        Updates an existing server.

        Parameters:
        - server_id: Server ID.
        - dto: ServerUpdateDto object.

        Returns:
        - ServerDto: ServerDto object.
        """
        mapped_entity = self.servers_mapper.update_dto_to_entity(
            server_id=server_id,
            dto=dto
        )

        updated_entity = await self.servers_repository.update_one(
            entity=mapped_entity
        )

        if not updated_entity:
            raise NotFoundError("Server {server_id} not found", server_id=server_id)

        await self._invalidate_servers(
            server_ids=[server_id]
        )

        return self.servers_mapper.entity_to_dto(
            entity=updated_entity
        )

    async def fail_stuck(
        self,
        updated_before: Optional[datetime] = None
    ) -> List[int]:
        """
        Marks servers stuck in installation or upgrade as failed.

        Installation states become INSTALL_FAILED and UPGRADING becomes UPGRADE_FAILED, each with one
        statement; only the changed servers are dropped from the cache.

        Parameters:
        - updated_before: Only servers last updated before this moment (all when None).

        Returns:
        - List: IDs of the servers marked as failed.
        """
        async with self.transactions_manager as transaction:
            install_failed_ids = await self.servers_repository.update_many_states(
                from_states=[
                    ServerStateEnum.PENDING,
                    ServerStateEnum.INSTALLATION
                ],
                to_state=ServerStateEnum.INSTALL_FAILED,
                updated_before=updated_before,
                session=transaction.session
            )

            upgrade_failed_ids = await self.servers_repository.update_many_states(
                from_states=[
                    ServerStateEnum.UPGRADING
                ],
                to_state=ServerStateEnum.UPGRADE_FAILED,
                updated_before=updated_before,
                session=transaction.session
            )

        server_ids = install_failed_ids + upgrade_failed_ids

        if server_ids:
            await self._invalidate_servers(
                server_ids=server_ids
            )

        return server_ids

    async def delete_one(
        self,
        server_id: int
    ) -> None:
        """
        Deletes an existing server.

        Parameters:
        - server_id: Server ID.

        Returns:
        - None
        """
        received_entity = await self.servers_repository.get_one_by_id(
            server_id=server_id
        )

        if not received_entity:
            raise NotFoundError("Server {server_id} not found", server_id=server_id)

        if received_entity.state in (ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION):
            raise ConflictError("Server {server_id} is still being installed", server_id=server_id)

        if received_entity.state == ServerStateEnum.UPGRADING:
            raise ConflictError("Server {server_id} is still being upgraded", server_id=server_id)

        await self.servers_repository.delete_one(
            server_id=server_id
        )

        await self._invalidate_servers(
            server_ids=[server_id],
            with_attributes=True
        )

        game_module, loader = self._get_server_data(
            server=received_entity
        )

        await self.queue.enqueue(
            loader.servers_service.delete,
            server_id=received_entity.id
        )

    async def delete_many(
        self,
        server_ids: List[int]
    ) -> None:
        """
        Deletes multiple existing servers.

        Parameters:
        - server_ids: List of server IDs.

        Returns:
        - None.
        """
        server_ids_batch = Batch(server_ids)

        received_entities = await self.servers_repository.get_many_by_ids(
            server_ids=server_ids_batch
        )

        if not received_entities:
            raise NotFoundError("Servers not found")

        installing = [
            server for server in received_entities
            if server.state in (ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION)
        ]

        if installing:
            raise ConflictError("Some servers are still being installed")

        upgrading = [
            server for server in received_entities
            if server.state == ServerStateEnum.UPGRADING
        ]

        if upgrading:
            raise ConflictError("Some servers are still being upgraded")

        await self.servers_repository.delete_many(
            server_ids=server_ids_batch
        )

        await self._invalidate_servers(
            server_ids=[entity.id for entity in received_entities],
            with_attributes=True
        )

        for entity in received_entities:
            game_name = entity.game.name.value
            game_module = self.game_modules.get(game_name)

            if not game_module:
                self.logger.warning(f'Game "{game_name}" not found')
                continue

            loader_name = entity.loader.name.value
            loader = game_module.loaders.get(loader_name)

            if not loader:
                self.logger.warning(f'Loader "{loader_name}" not found')
                continue

            await self.queue.enqueue(
                loader.servers_service.delete,
                server_id=entity.id
            )

    async def cancel_one(
        self,
        server_id: int
    ) -> None:
        """
        Cancels a running installation or upgrade of an existing server.

        The queued install/upgrade task is stopped first (a running "docker build" or installer
        included), then the game module cleans up what it left.

        Parameters:
        - server_id: Server ID.

        Returns:
        - None.
        """
        received_entity = await self.servers_repository.get_one_by_id(
            server_id=server_id
        )

        if not received_entity:
            raise NotFoundError("Server {server_id} not found", server_id=server_id)

        if received_entity.state in (ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION):
            canceled_state = ServerStateEnum.INSTALL_CANCELED
        elif received_entity.state == ServerStateEnum.UPGRADING:
            canceled_state = ServerStateEnum.UPGRADE_CANCELED
        else:
            raise ConflictError("Server {server_id} has nothing to cancel", server_id=server_id)

        game_module, loader = self._get_server_data(
            server=received_entity
        )

        await self.queue.cancel(
            task_key=QueueConstants.SERVER_TASK_KEY.format(
                server_id=server_id
            )
        )

        await loader.servers_service.cancel(
            server_id=server_id,
            state=canceled_state
        )

    async def start(
        self,
        server_id: int
    ) -> None:
        """
        Starts an existing server.

        Parameters:
        - server_id: Server ID.

        Returns:
        - None.
        """
        game_module = await self._get_server_module(
            server_id=server_id
        )

        container = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        await game_module.container.clients.containers.container_start(
            container_name=container
        )

    async def stop(
        self,
        server_id: int
    ) -> None:
        """
        Stops an existing server.

        Parameters:
        - server_id: Server ID.

        Returns:
        - None.
        """
        game_module = await self._get_server_module(
            server_id=server_id
        )

        container = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        await game_module.container.clients.containers.container_stop(
            container_name=container
        )

    async def restart(
        self,
        server_id: int
    ) -> None:
        """
        Restarts an existing server.

        Parameters:
        - server_id: Server ID.

        Returns:
        - None.
        """
        game_module = await self._get_server_module(
            server_id=server_id
        )

        container = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        await game_module.container.clients.containers.container_restart(
            container_name=container
        )

    async def execute(
        self,
        server_id: int,
        dto: ServerExecuteDto
    ) -> None:
        """
        Executes a command inside the server container.

        Parameters:
        - server_id: Server ID.
        - dto: ServerExecuteDto object.

        Returns:
        - None.

        Raises:
        - ValidationError: If the command contains control characters (e.g. newlines).
        """
        if any(ord(char) < 32 or ord(char) == 127 for char in dto.command):
            raise ValidationError("Command contains invalid characters")

        game_module = await self._get_server_module(
            server_id=server_id
        )

        container = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        command = ServerCommand([
            "sh",
            "-c",
            f'printf "%s\\n" "$1" > {ContainerConstants.SERVER_FIFO}',
            "cobalt_execute",
            dto.command
        ])

        await game_module.container.clients.containers.container_execute(
            container_name=container,
            command=command.value
        )

    async def status(
        self,
        server_id: int
    ) -> ServerStatusDto:
        """
        Gets the server container status.

        Parameters:
        - server_id: Server ID.

        Returns:
        - ServerStatusDto: ServerStatusDto object.
        """
        game_module = await self._get_server_module(
            server_id=server_id
        )

        container = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        status = await game_module.container.clients.containers.container_status(
            container_name=container
        )

        return self.servers_mapper.status_dataclass_to_dto(
            dataclass=status
        )

    async def subscribe_states(
        self,
        connection_id: int
    ) -> None:
        """
        Subscribes to servers states.

        Parameters:
        - connection_id: Connection ID.

        Returns:
        - None.
        """
        await self.connections_manager.join_room(
            connection_id=connection_id,
            room_name=RoomsConstants.SERVERS_STATES_KEY
        )

    async def unsubscribe_states(
        self,
        connection_id: int
    ) -> None:
        """
        Unsubscribes from servers states.

        Parameters:
        - connection_id: Connection ID.

        Returns:
        - None.
        """
        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=RoomsConstants.SERVERS_STATES_KEY
        )