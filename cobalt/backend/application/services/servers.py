#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import Any, Awaitable, Callable, ClassVar, Dict, List, Optional, Tuple

from domain.entities import ServerEntity
from domain.enums import ServerStateEnum
from domain.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)
from domain.repositories import AbstractServersRepository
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
from application.managers.events.shared import ServerEventEnum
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
    Game servers with their containers, see :class:`AbstractServersService`.
    """
    _DELETABLE_STATES: ClassVar[Tuple[ServerStateEnum, ...]] = (
        ServerStateEnum.INSTALLED,
        ServerStateEnum.INSTALL_FAILED,
        ServerStateEnum.INSTALL_CANCELED,
        ServerStateEnum.UPGRADE_FAILED,
        ServerStateEnum.UPGRADE_CANCELED,
        ServerStateEnum.DELETE_FAILED
    )
    _CONTROLLABLE_STATES: ClassVar[Tuple[ServerStateEnum, ...]] = (
        ServerStateEnum.INSTALLED,
        ServerStateEnum.UPGRADE_FAILED,
        ServerStateEnum.UPGRADE_CANCELED
    )
    _UNFINISHED_STATES: ClassVar[Tuple[ServerStateEnum, ...]] = (
        ServerStateEnum.PENDING,
        ServerStateEnum.INSTALLATION,
        ServerStateEnum.UPGRADING
    )

    cache_client: AbstractCacheClient
    connections_manager: AbstractConnectionsManager
    servers_repository: AbstractServersRepository
    servers_mapper: AbstractServersServiceMapper
    games_service: AbstractGamesService
    loaders_service: AbstractLoadersService
    transactions_manager: AbstractTransactionsManager
    queue: AbstractQueue
    deletion_queue: AbstractQueue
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
        deletion_queue: AbstractQueue,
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
        self.deletion_queue = deletion_queue
        self.game_modules = game_modules

    def _get_server_data(
        self,
        server: ServerEntity
    ) -> Tuple[AbstractGameModule, AbstractLoader]:
        """
        Gets a server game module and loader.

        Parameters:
        - server: Server with its game and loader.

        Returns:
        - Tuple: :class:`AbstractGameModule` and :class:`AbstractLoader` objects.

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
        - Tuple: :class:`AbstractGameModule` and :class:`AbstractLoader` objects.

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

        Called before any database transaction is opened: it is a network request and must not hold a pooled connection
        while it waits.

        Parameters:
        - loader: :class:`AbstractLoader`.
        - version: Loader version.

        Returns:
        - Optional[str]: Download link, or None if the loader does not provide one.

        Raises:
        - UnexpectedError: If the source of the game files cannot be reached.
        """
        try:
            return await loader.get_download_link(
                version=version
            )
        except NotImplementedError:
            return None

    def _get_server_module(
        self,
        server: ServerDto
    ) -> AbstractGameModule:
        """
        Gets a server game module.

        Parameters:
        - server: :class:`ServerDto`.

        Returns:
        - AbstractGameModule: :class:`AbstractGameModule`.

        Raises:
        - NotFoundError: If the module of the game is not enabled.
        """
        game_module = self.game_modules.get(server.game.name)

        if not game_module:
            raise NotFoundError('Game "{name}" not found', name=server.game.name)

        return game_module

    async def _get_controllable_server_module(
        self,
        server_id: int
    ) -> AbstractGameModule:
        """
        Gets a server game module if the server may be started, stopped and receive commands now.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - AbstractGameModule: :class:`AbstractGameModule`.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is not installed or is being installed, upgraded or deleted.
        """
        server = await self.get_one_by_id(
            server_id=server_id
        )

        if server.state in (ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION):
            raise ConflictError("Server {server_id} is still being installed", server_id=server_id)

        if server.state == ServerStateEnum.UPGRADING:
            raise ConflictError("Server {server_id} is still being upgraded", server_id=server_id)

        if server.state in (ServerStateEnum.DELETING, ServerStateEnum.DELETE_FAILED):
            raise ConflictError("Server {server_id} is being deleted", server_id=server_id)

        if server.state not in self._CONTROLLABLE_STATES:
            raise ConflictError("Server {server_id} is not installed", server_id=server_id)

        return self._get_server_module(
            server=server
        )

    def _get_server_tags(
        self,
        server: ServerDto
    ) -> List[str]:
        """
        Returns the cache tags of a server: its game's (the server embeds its game and loader).

        Parameters:
        - server: :class:`ServerDto`.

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
        - server_ids: IDs of the servers.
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
        Gets one page of servers, from the cache if it is there.

        Parameters:
        - dto: :class:`ServersGetPageDto` with the page, search and sorting.

        Returns:
        - ServersPageDto: :class:`ServersPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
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
        Gets a server by the ID.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - ServerDto: :class:`ServerDto` that was found.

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
        Creates a server and puts its installation into the queue.

        Parameters:
        - dto: :class:`ServerCreateDto` with the values of the new server.

        Returns:
        - ServerDto: :class:`ServerDto` that was created.

        Raises:
        - NotFoundError: If the game does not have this loader, if the loader does not have this version, or if the game
          or the loader does not exist or is not enabled.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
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
            self._run_server_task,
            task_key=QueueConstants.SERVER_TASK_KEY.format(
                server_id=created_entity.id
            ),
            operation=loader.servers_service.create,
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

        Only the state is changed here: the new version is written by the upgrade task after it succeeds, so a failed or
        canceled upgrade keeps the old one.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`ServerUpgradeDto`.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, if the game or the loader does not exist or is not enabled, or if
          the loader does not have this version.
        - ConflictError: If the server is not installed or is being installed, upgraded or deleted, if its state has
          changed in the meantime, if the game does not support upgrades, if the server already has this version, or if
          the version is not newer than the installed one.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        """
        received_entity = await self.get_one_by_id(
            server_id=server_id
        )

        if received_entity.state in (ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION):
            raise ConflictError("Server {server_id} is still being installed", server_id=server_id)

        if received_entity.state == ServerStateEnum.UPGRADING:
            raise ConflictError("Server {server_id} is already being upgraded", server_id=server_id)

        if received_entity.state in (ServerStateEnum.DELETING, ServerStateEnum.DELETE_FAILED):
            raise ConflictError("Server {server_id} is being deleted", server_id=server_id)

        if received_entity.state not in self._CONTROLLABLE_STATES:
            raise ConflictError("Server {server_id} is not installed", server_id=server_id)

        game_module, loader = self._get_game_loader(
            game_name=received_entity.game.name,
            loader_name=received_entity.loader.name
        )

        if not loader.servers_service.is_upgrade_supported:
            raise ConflictError('Upgrade is not supported for "{name}" servers', name=received_entity.loader.name)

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

        download_link = await self._get_download_link(
            loader=loader,
            version=dto.version
        )

        # The state may have changed while the download link was requested, for example by a deletion.
        async with self.transactions_manager as transaction:
            updated_ids = await self.servers_repository.update_many_states(
                from_states=list(self._CONTROLLABLE_STATES),
                to_state=ServerStateEnum.UPGRADING,
                server_ids=Batch([server_id]),
                session=transaction.session
            )

            if not updated_ids:
                raise ConflictError("The server state has changed, try again")

        await self._invalidate_servers(
            server_ids=[server_id]
        )

        await self.queue.enqueue(
            self._run_server_task,
            task_key=QueueConstants.SERVER_TASK_KEY.format(
                server_id=server_id
            ),
            operation=loader.servers_service.upgrade,
            server_id=server_id,
            version=dto.version,
            download_link=download_link
        )

    async def update_one(
        self,
        server_id: int,
        dto: ServerUpdateDto
    ) -> ServerDto:
        """
        Changes a server.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`ServerUpdateDto` with the changed values.

        Returns:
        - ServerDto: :class:`ServerDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server does not exist.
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

    async def _run_server_task(
        self,
        operation: Callable[..., Awaitable[None]],
        server_id: int,
        version: str,
        download_link: Optional[str]
    ) -> None:
        """
        Runs an installation or upgrade of a game module. If it ends without setting a final state (for example, there
        were no free ports), the server is marked as failed, so it does not look as if it was still being installed.

        Parameters:
        - operation: Method `create` or `upgrade` of :class:`AbstractGameServersService`.
        - server_id: ID of the server.
        - version: Version of the game.
        - download_link: Address of the server files.

        Returns:
        - None.
        """
        try:
            await operation(
                server_id=server_id,
                version=version,
                download_link=download_link
            )
        except Exception:
            await self._fail_unfinished(
                server_ids=Batch([server_id])
            )

            raise

        await self._fail_unfinished(
            server_ids=Batch([server_id])
        )

    async def _fail_unfinished(
        self,
        updated_before: Optional[datetime] = None,
        server_ids: Optional[Batch[int]] = None
    ) -> List[int]:
        """
        Marks servers that are being installed or upgraded as failed and tells the subscribers about it.

        Installation states become INSTALL_FAILED and UPGRADING becomes UPGRADE_FAILED, each with one statement; only
        the changed servers are dropped from the cache.

        Parameters:
        - updated_before: Only servers last updated before this moment (all when None).
        - server_ids: Only these servers (all when None).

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
                server_ids=server_ids,
                session=transaction.session
            )

            upgrade_failed_ids = await self.servers_repository.update_many_states(
                from_states=[
                    ServerStateEnum.UPGRADING
                ],
                to_state=ServerStateEnum.UPGRADE_FAILED,
                updated_before=updated_before,
                server_ids=server_ids,
                session=transaction.session
            )

        failed_ids = install_failed_ids + upgrade_failed_ids

        if failed_ids:
            await self._invalidate_servers(
                server_ids=failed_ids
            )

        for state, state_server_ids in (
            (ServerStateEnum.INSTALL_FAILED, install_failed_ids),
            (ServerStateEnum.UPGRADE_FAILED, upgrade_failed_ids)
        ):
            for server_id in state_server_ids:
                await self._send_server_state(
                    server_id=server_id,
                    data={
                        "state": state
                    }
                )

        return failed_ids

    async def fail_stuck(
        self,
        updated_before: Optional[datetime] = None
    ) -> List[int]:
        """
        Stops the tasks of the servers stuck in installation or upgrade and marks the servers as failed, see
        :meth:`_fail_unfinished`.

        Parameters:
        - updated_before: Only servers last updated before this moment (all when None, for the start of the application:
          the queue has no tasks yet).

        Returns:
        - List: IDs of the servers marked as failed.
        """
        if updated_before is not None:
            for state in self._UNFINISHED_STATES:
                servers = await self.servers_repository.get_many_by_state(
                    state=state
                )

                for server in servers:
                    if server.updated_at < updated_before:
                        await self.queue.cancel(
                            task_key=QueueConstants.SERVER_TASK_KEY.format(
                                server_id=server.id
                            )
                        )

        return await self._fail_unfinished(
            updated_before=updated_before
        )

    async def get_states(self) -> Dict[int, ServerStateEnum]:
        """
        Gets the states of all servers, always from the database.

        Parameters:
        - None.

        Returns:
        - Dict: State by the ID of the server.
        """
        return await self.servers_repository.get_states()

    async def _send_server_state(
        self,
        server_id: int,
        data: Dict[str, Any]
    ) -> None:
        """
        Sends a change of the server to all subscribers of the servers states.

        Parameters:
        - server_id: ID of the server.
        - data: Changed fields.

        Returns:
        - None.
        """
        await self.connections_manager.send_to_room(
            room_name=RoomsConstants.SERVERS_STATES_KEY,
            data={
                "type": "message",
                "event": ServerEventEnum.SERVER_STATE,
                "data": {
                    "server_id": server_id,
                    **data
                }
            }
        )

    async def _start_deletion(
        self,
        servers: List[ServerEntity]
    ) -> None:
        """
        Marks the servers as being deleted and enqueues their cleanup.

        The rows stay in the database until the containers and files are removed, so a deletion interrupted by a restart
        is continued by :meth:`resume_deletions`.

        Parameters:
        - servers: :class:`ServerEntity` objects.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the game module or the loader of a server is not enabled.
        - ConflictError: If the state of a server has changed in the meantime.
        """
        for server in servers:
            self._get_server_data(
                server=server
            )

        server_ids = [server.id for server in servers]

        async with self.transactions_manager as transaction:
            updated_ids = await self.servers_repository.update_many_states(
                from_states=list(self._DELETABLE_STATES),
                to_state=ServerStateEnum.DELETING,
                server_ids=Batch(server_ids),
                session=transaction.session
            )

            if len(updated_ids) != len(server_ids):
                raise ConflictError("The server state has changed, try again")

        await self._invalidate_servers(
            server_ids=server_ids
        )

        for server in servers:
            await self._send_server_state(
                server_id=server.id,
                data={
                    "state": ServerStateEnum.DELETING
                }
            )

            await self.deletion_queue.enqueue(
                self._delete_server,
                server=server
            )

    async def _delete_server(
        self,
        server: ServerEntity
    ) -> None:
        """
        Removes the containers and files of a server, then its database row. If something could not be removed, the
        server is kept as DELETE_FAILED and can be deleted again.

        Parameters:
        - server: Server with its game and loader.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        """
        try:
            _, loader = self._get_server_data(
                server=server
            )

            await loader.servers_service.delete(
                server_id=server.id
            )
        except Exception:
            await self.update_one(
                server_id=server.id,
                dto=ServerUpdateDto(
                    state=ServerStateEnum.DELETE_FAILED
                )
            )

            await self._send_server_state(
                server_id=server.id,
                data={
                    "state": ServerStateEnum.DELETE_FAILED
                }
            )

            raise

        await self.servers_repository.delete_one(
            server_id=server.id
        )

        await self._invalidate_servers(
            server_ids=[server.id],
            with_attributes=True
        )

        await self._send_server_state(
            server_id=server.id,
            data={
                "deleted": True
            }
        )

    async def resume_deletions(self) -> None:
        """
        Continues the deletions interrupted by a restart: the in-process queue lost their tasks.

        Parameters:
        - None.

        Returns:
        - None.
        """
        servers = await self.servers_repository.get_many_by_state(
            state=ServerStateEnum.DELETING
        )

        for server in servers:
            await self.deletion_queue.enqueue(
                self._delete_server,
                server=server
            )

    async def delete_one(
        self,
        server_id: int
    ) -> None:
        """
        Starts the deletion of an existing server: it is marked as DELETING and disappears after its container and files
        are removed.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the state of a server has changed
          in the meantime.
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

        if received_entity.state == ServerStateEnum.DELETING:
            raise ConflictError("Server {server_id} is being deleted", server_id=server_id)

        await self._start_deletion(
            servers=[received_entity]
        )

    async def delete_many(
        self,
        server_ids: List[int]
    ) -> None:
        """
        Starts the deletion of multiple existing servers: all of them, or none if one cannot be deleted.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - None.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If a server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If a server is being installed, upgraded or deleted, or if the state of a server has changed in
          the meantime.
        """
        received_entities = await self.servers_repository.get_many_by_ids(
            server_ids=Batch(server_ids)
        )

        if not received_entities:
            raise NotFoundError("Servers not found")

        states = {server.state for server in received_entities}

        if states & {ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION}:
            raise ConflictError("Some servers are still being installed")

        if ServerStateEnum.UPGRADING in states:
            raise ConflictError("Some servers are still being upgraded")

        if ServerStateEnum.DELETING in states:
            raise ConflictError("Some servers are already being deleted")

        await self._start_deletion(
            servers=received_entities
        )

    async def cancel_one(
        self,
        server_id: int
    ) -> None:
        """
        Cancels a running installation or upgrade of an existing server.

        The queued install/upgrade task is stopped first (a running "docker build" or installer included), then the game
        module cleans up what it left.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If no installation or upgrade is running.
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

        # The task could finish before it was stopped: a server that is ready must not be removed.
        stopped_entity = await self.servers_repository.get_one_by_id(
            server_id=server_id
        )

        if not stopped_entity or stopped_entity.state not in self._UNFINISHED_STATES:
            raise ConflictError("Server {server_id} has nothing to cancel", server_id=server_id)

        await loader.servers_service.cancel(
            server_id=server_id,
            state=canceled_state
        )

    async def start(
        self,
        server_id: int
    ) -> None:
        """
        Starts the container of a server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted.
        """
        game_module = await self._get_controllable_server_module(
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
        Stops the container of a server and waits until the game has saved the world.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted.
        """
        game_module = await self._get_controllable_server_module(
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
        Stops the container of a server and starts it again.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted.
        """
        game_module = await self._get_controllable_server_module(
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
        Sends a command to the console of the game. Its answer comes with the logs.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`ServerExecuteDto`.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ValidationError: If the command contains control characters (e.g. newlines).
        - ConflictError: If the server is not running or is being installed, upgraded or deleted.
        """
        if any(ord(char) < 32 or ord(char) == 127 for char in dto.command):
            raise ValidationError("Command contains invalid characters")

        game_module = await self._get_controllable_server_module(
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

        try:
            await game_module.container.clients.containers.container_execute(
                container_name=container,
                command=command.value
            )
        except ConflictError as e:
            raise ConflictError("Server {server_id} is not running", server_id=server_id) from e

    async def status(
        self,
        server_id: int
    ) -> ServerStatusDto:
        """
        Gets whether the container of a server runs and the port of the server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - ServerStatusDto: :class:`ServerStatusDto`.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        """
        server = await self.get_one_by_id(
            server_id=server_id
        )

        game_module = self._get_server_module(
            server=server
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
        Starts sending the state changes of all servers to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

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
        Stops sending the state changes of the servers to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=RoomsConstants.SERVERS_STATES_KEY
        )