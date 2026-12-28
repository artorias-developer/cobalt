#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Dict

from domain.enums import EnvironmentEnum
from domain.repositories import (
    AbstractRolesRepository,
    AbstractUsersRepository,
    AbstractGamesRepository,
    AbstractLoadersRepository,
    AbstractServersRepository,
    AbstractSettingsRepository,
    AbstractAttributesRepository
)
from application.contracts.databases import AbstractTransactionsManager
from application.contracts.queues import AbstractQueue
from application.services.files import FilesService
from application.contracts.clients import AbstractCacheClient
from application.contracts.managers import (
    AbstractConnectionsManager,
    AbstractArchivesManager
)
from application.contracts.clients import AbstractContainersClient
from application.contracts.clients import AbstractMetricsClient
from application.contracts.games import AbstractGameModule
from application.contracts.services import (
    AbstractRolesService,
    AbstractSettingsService,
    AbstractUsersService,
    AbstractServersService,
    AbstractAuthService,
    AbstractGamesService,
    AbstractLoadersService,
    AbstractLogsService,
    AbstractMetricsService,
    AbstractAttributesService,
    AbstractFilesService
)
from application.contracts.hashers import AbstractHasher
from application.contracts.mappers import (
    AbstractRolesServiceMapper,
    AbstractUsersServiceMapper,
    AbstractGamesServiceMapper,
    AbstractLoadersServiceMapper,
    AbstractLogsServiceMapper,
    AbstractMetricsServiceMapper,
    AbstractServersServiceMapper,
    AbstractSettingsServiceMapper,
    AbstractAttributesServiceMapper
)
from application.contracts.loggers import AbstractLogger
from application.services import (
    AttributesService,
    AuthService,
    GamesService,
    LoadersService,
    LogsService,
    MetricsService,
    RolesService,
    ServersService,
    SettingsService,
    UsersService
)
from infrastructure.configs import ApplicationConfig
from composition.dataclasses import (
    ServicesContainer,
    ManagersContainer,
    ClientsContainer,
    MappersContainer,
    DatabaseContainer
)


def create_roles_service(
    cache_client: AbstractCacheClient,
    roles_repository: AbstractRolesRepository,
    roles_mapper: AbstractRolesServiceMapper,
    connections_manager: AbstractConnectionsManager
) -> AbstractRolesService:
    """
    Creates the roles service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - roles_repository: :class:`AbstractRolesRepository`.
    - roles_mapper: :class:`AbstractRolesServiceMapper` for the conversions.
    - connections_manager: :class:`AbstractConnectionsManager`.

    Returns:
    - AbstractRolesService: :class:`RolesService` that is ready to use.
    """
    return RolesService(
        cache_client=cache_client,
        roles_repository=roles_repository,
        roles_mapper=roles_mapper,
        connections_manager=connections_manager
    )

def create_settings_service(
    config: ApplicationConfig,
    cache_client: AbstractCacheClient,
    settings_repository: AbstractSettingsRepository,
    settings_mapper: AbstractSettingsServiceMapper,
    containers_client: AbstractContainersClient,
    connections_manager: AbstractConnectionsManager,
    servers_service: AbstractServersService,
    users_service: AbstractUsersService,
    queue: AbstractQueue,
    logger: AbstractLogger
) -> AbstractSettingsService:
    """
    Creates the settings service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.
    - cache_client: :class:`AbstractCacheClient`.
    - settings_repository: :class:`AbstractSettingsRepository`.
    - settings_mapper: :class:`AbstractSettingsServiceMapper` for the conversions.
    - containers_client: :class:`AbstractContainersClient`.
    - connections_manager: :class:`AbstractConnectionsManager`.
    - servers_service: :class:`AbstractServersService`.
    - users_service: :class:`AbstractUsersService`.
    - queue: :class:`AbstractQueue` for the long tasks.
    - logger: Logger of the application.

    Returns:
    - AbstractSettingsService: :class:`SettingsService` that is ready to use.
    """
    return SettingsService(
        cache_client=cache_client,
        settings_repository=settings_repository,
        settings_mapper=settings_mapper,
        containers_client=containers_client,
        servers_service=servers_service,
        users_service=users_service,
        connections_manager=connections_manager,
        queue=queue,
        logger=logger,
        app_containers_dir=config.server.app_containers_dir
    )

def create_users_service(
    cache_client: AbstractCacheClient,
    users_repository: AbstractUsersRepository,
    users_mapper: AbstractUsersServiceMapper,
    hasher: AbstractHasher,
    roles_service: AbstractRolesService,
    connections_manager: AbstractConnectionsManager
) -> AbstractUsersService:
    """
    Creates the users service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - users_repository: :class:`AbstractUsersRepository`.
    - users_mapper: :class:`AbstractUsersServiceMapper` for the conversions.
    - hasher: :class:`AbstractHasher`.
    - roles_service: :class:`AbstractRolesService`.
    - connections_manager: :class:`AbstractConnectionsManager`.

    Returns:
    - AbstractUsersService: :class:`UsersService` that is ready to use.
    """
    return UsersService(
        cache_client=cache_client,
        users_repository=users_repository,
        users_mapper=users_mapper,
        hasher=hasher,
        roles_service=roles_service,
        connections_manager=connections_manager
    )

def create_auth_service(
    cache_client: AbstractCacheClient,
    users_service: AbstractUsersService,
    hasher: AbstractHasher,
    connections_manager: AbstractConnectionsManager
) -> AbstractAuthService:
    """
    Creates the auth service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - users_service: :class:`AbstractUsersService`.
    - hasher: :class:`AbstractHasher`.
    - connections_manager: :class:`AbstractConnectionsManager`.

    Returns:
    - AbstractAuthService: :class:`AuthService` that is ready to use.
    """
    return AuthService(
        cache_client=cache_client,
        users_service=users_service,
        hasher=hasher,
        connections_manager=connections_manager
    )

def create_games_service(
    cache_client: AbstractCacheClient,
    games_repository: AbstractGamesRepository,
    games_mapper: AbstractGamesServiceMapper
) -> AbstractGamesService:
    """
    Creates the games service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - games_repository: :class:`AbstractGamesRepository`.
    - games_mapper: :class:`AbstractGamesServiceMapper` for the conversions.

    Returns:
    - AbstractGamesService: :class:`GamesService` that is ready to use.
    """
    return GamesService(
        cache_client=cache_client,
        games_repository=games_repository,
        games_mapper=games_mapper
    )

def create_loaders_service(
    cache_client: AbstractCacheClient,
    loaders_repository: AbstractLoadersRepository,
    loaders_mapper: AbstractLoadersServiceMapper
) -> AbstractLoadersService:
    """
    Creates the loaders service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - loaders_repository: :class:`AbstractLoadersRepository`.
    - loaders_mapper: :class:`AbstractLoadersServiceMapper` for the conversions.

    Returns:
    - AbstractLoadersService: :class:`LoadersService` that is ready to use.
    """
    return LoadersService(
        cache_client=cache_client,
        loaders_repository=loaders_repository,
        loaders_mapper=loaders_mapper
    )

def create_logs_service(
    logs_mapper: AbstractLogsServiceMapper,
    containers_client: AbstractContainersClient,
    connections_manager: AbstractConnectionsManager,
    servers_service: AbstractServersService,
    game_modules: Dict[str, AbstractGameModule],
    environment: EnvironmentEnum,
    logger: AbstractLogger
) -> AbstractLogsService:
    """
    Creates the logs service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - logs_mapper: :class:`AbstractLogsServiceMapper` for the conversions.
    - containers_client: :class:`AbstractContainersClient`.
    - connections_manager: :class:`AbstractConnectionsManager`.
    - servers_service: :class:`AbstractServersService`.
    - game_modules: Enabled game modules by their names.
    - environment: :class:`EnvironmentEnum` value.
    - logger: Logger of the application.

    Returns:
    - AbstractLogsService: :class:`LogsService` that is ready to use.
    """
    return LogsService(
        logs_mapper=logs_mapper,
        containers_client=containers_client,
        connections_manager=connections_manager,
        servers_service=servers_service,
        game_modules=game_modules,
        app_environment=environment,
        logger=logger
    )

def create_metrics_service(
    cache_client: AbstractCacheClient,
    metrics_client: AbstractMetricsClient,
    metrics_mapper: AbstractMetricsServiceMapper,
    connections_manager: AbstractConnectionsManager
) -> AbstractMetricsService:
    """
    Creates the metrics service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - metrics_client: :class:`AbstractMetricsClient`.
    - metrics_mapper: :class:`AbstractMetricsServiceMapper` for the conversions.
    - connections_manager: :class:`AbstractConnectionsManager`.

    Returns:
    - AbstractMetricsService: :class:`MetricsService` that is ready to use.
    """
    return MetricsService(
        cache_client=cache_client,
        metrics_client=metrics_client,
        metrics_mapper=metrics_mapper,
        connections_manager=connections_manager
    )

def create_servers_service(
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
) -> AbstractServersService:
    """
    Creates the servers service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - connections_manager: :class:`AbstractConnectionsManager`.
    - servers_repository: :class:`AbstractServersRepository`.
    - servers_mapper: :class:`AbstractServersServiceMapper` for the conversions.
    - games_service: :class:`AbstractGamesService`.
    - loaders_service: :class:`AbstractLoadersService`.
    - transactions_manager: :class:`AbstractTransactionsManager` that ties the changes of several repositories together.
    - queue: :class:`AbstractQueue` for the long tasks.
    - deletion_queue: :class:`AbstractQueue` only for the deletions, so they never wait behind long installations.
    - game_modules: Enabled game modules by their names.

    Returns:
    - AbstractServersService: :class:`ServersService` that is ready to use.
    """
    return ServersService(
        cache_client=cache_client,
        connections_manager=connections_manager,
        servers_repository=servers_repository,
        servers_mapper=servers_mapper,
        games_service=games_service,
        loaders_service=loaders_service,
        transactions_manager=transactions_manager,
        queue=queue,
        deletion_queue=deletion_queue,
        game_modules=game_modules
    )

def create_attributes_service(
    cache_client: AbstractCacheClient,
    attributes_repository: AbstractAttributesRepository,
    attributes_mapper: AbstractAttributesServiceMapper
) -> AbstractAttributesService:
    """
    Creates the attributes service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - cache_client: :class:`AbstractCacheClient`.
    - attributes_repository: :class:`AbstractAttributesRepository`.
    - attributes_mapper: :class:`AbstractAttributesServiceMapper` for the conversions.

    Returns:
    - AbstractAttributesService: :class:`AttributesService` that is ready to use.
    """
    return AttributesService(
        cache_client=cache_client,
        attributes_repository=attributes_repository,
        attributes_mapper=attributes_mapper
    )

def create_files_service(
    config: ApplicationConfig,
    archives_manager: AbstractArchivesManager
) -> AbstractFilesService:
    """
    Creates the files service. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.
    - archives_manager: :class:`AbstractArchivesManager`.

    Returns:
    - AbstractFilesService: :class:`FilesService` that is ready to use.
    """
    return FilesService(
        app_containers_dir=config.server.app_containers_dir,
        archives_manager=archives_manager
    )

def create_services_container(
    config: ApplicationConfig,
    managers: ManagersContainer,
    clients: ClientsContainer,
    mappers: MappersContainer,
    database: DatabaseContainer,
    logger: AbstractLogger,
    hasher: AbstractHasher,
    queue: AbstractQueue,
    deletion_queue: AbstractQueue,
    game_modules: Dict[str, AbstractGameModule]
) -> ServicesContainer:
    """
    Creates the application services container. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.
    - managers: Managers of the application.
    - clients: :class:`ClientsContainer` with the clients.
    - mappers: Mappers of the application.
    - database: :class:`DatabaseContainer`.
    - logger: Logger of the application.
    - hasher: :class:`AbstractHasher`.
    - queue: :class:`AbstractQueue` for the long tasks.
    - deletion_queue: :class:`AbstractQueue` only for the deletions, so they never wait behind long installations.
    - game_modules: Enabled game modules by their names.

    Returns:
    - ServicesContainer: :class:`ServicesContainer` that is ready to use.
    """
    roles_service = create_roles_service(
        cache_client=clients.caches,
        roles_repository=database.repositories.roles,
        roles_mapper=mappers.services.roles,
        connections_manager=managers.connections
    )

    loaders_service = create_loaders_service(
        cache_client=clients.caches,
        loaders_repository=database.repositories.loaders,
        loaders_mapper=mappers.services.loaders
    )

    games_service = create_games_service(
        cache_client=clients.caches,
        games_repository=database.repositories.games,
        games_mapper=mappers.services.games
    )

    servers_service = create_servers_service(
        cache_client=clients.caches,
        connections_manager=managers.connections,
        servers_repository=database.repositories.servers,
        servers_mapper=mappers.services.servers,
        games_service=games_service,
        loaders_service=loaders_service,
        transactions_manager=database.transactions_manager,
        queue=queue,
        deletion_queue=deletion_queue,
        game_modules=game_modules
    )

    users_service = create_users_service(
        cache_client=clients.caches,
        users_repository=database.repositories.users,
        users_mapper=mappers.services.users,
        hasher=hasher,
        roles_service=roles_service,
        connections_manager=managers.connections
    )

    settings_service = create_settings_service(
        config=config,
        cache_client=clients.caches,
        settings_repository=database.repositories.settings,
        settings_mapper=mappers.services.settings,
        containers_client=clients.containers,
        servers_service=servers_service,
        users_service=users_service,
        connections_manager=managers.connections,
        queue=queue,
        logger=logger
    )

    auth_service = create_auth_service(
        cache_client=clients.caches,
        users_service=users_service,
        hasher=hasher,
        connections_manager=managers.connections
    )

    logs_service = create_logs_service(
        logs_mapper=mappers.services.logs,
        containers_client=clients.containers,
        connections_manager=managers.connections,
        servers_service=servers_service,
        game_modules=game_modules,
        environment=config.server.environment,
        logger=logger
    )

    metrics_service = create_metrics_service(
        cache_client=clients.caches,
        metrics_client=clients.metrics,
        metrics_mapper=mappers.services.metrics,
        connections_manager=managers.connections
    )

    attributes_service = create_attributes_service(
        cache_client=clients.caches,
        attributes_repository=database.repositories.attributes,
        attributes_mapper=mappers.services.attributes
    )

    files_service = create_files_service(
        config=config,
        archives_manager=managers.archives
    )

    return ServicesContainer(
        attributes=attributes_service,
        auth=auth_service,
        files=files_service,
        games=games_service,
        loaders=loaders_service,
        logs=logs_service,
        metrics=metrics_service,
        roles=roles_service,
        servers=servers_service,
        settings=settings_service,
        users=users_service
    )
