#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from typing import Any, List

from application.contracts.databases import AbstractTransactionsManager
from domain.repositories import (
    AbstractAttributesRepository,
    AbstractGamesRepository,
    AbstractLoadersRepository,
    AbstractRolesRepository,
    AbstractServersRepository,
    AbstractSettingsRepository,
    AbstractUsersRepository
)
from application.contracts.queues import AbstractQueue
from application.contracts.clients import (
    AbstractCacheClient,
    AbstractContainersClient,
    AbstractMetricsClient,
    AbstractHttpClient,
    AbstractRepositoriesClient,
    AbstractSocketClient
)
from application.contracts.mappers import (
    AbstractAttributesServiceMapper,
    AbstractGamesServiceMapper,
    AbstractLoadersServiceMapper,
    AbstractLogsServiceMapper,
    AbstractMetricsServiceMapper,
    AbstractRolesServiceMapper,
    AbstractServersServiceMapper,
    AbstractSettingsServiceMapper,
    AbstractUsersServiceMapper
)
from application.contracts.services import (
    AbstractAttributesService,
    AbstractAuthService,
    AbstractGamesService,
    AbstractLoadersService,
    AbstractLogsService,
    AbstractMetricsService,
    AbstractRolesService,
    AbstractServersService,
    AbstractSettingsService,
    AbstractUsersService,
    AbstractFilesService
)
from application.contracts.hashers import AbstractHasher
from application.contracts.managers import (
    AbstractEventsManager,
    AbstractConnectionsManager,
    AbstractArchivesManager,
    AbstractI18nManager
)
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.schedulers import (
    AbstractScheduler,
    AbstractJob
)
from infrastructure.contracts.databases.mappers import (
    AbstractAttributesRepositoryMapper,
    AbstractGamesRepositoryMapper,
    AbstractLoadersRepositoryMapper,
    AbstractRolesRepositoryMapper,
    AbstractServersRepositoryMapper,
    AbstractSettingsRepositoryMapper,
    AbstractUsersRepositoryMapper
)
from presentation.contracts.http.mappers import (
    AbstractAttributesRouterMapper,
    AbstractAuthRouterMapper,
    AbstractGamesRouterMapper,
    AbstractLoadersRouterMapper,
    AbstractLogsRouterMapper,
    AbstractMetricsRouterMapper,
    AbstractRolesRouterMapper,
    AbstractServersRouterMapper,
    AbstractSettingsRouterMapper,
    AbstractUsersRouterMapper,
    AbstractFilesRouterMapper
)


@dataclass(slots=True)
class SchedulerJob:
    """
    Job of the scheduler with the time it runs at.
    """
    name: str
    instance: AbstractJob
    trigger: Any

@dataclass(slots=True)
class ManagersContainer:
    """
    Managers of the application.
    """
    i18n: AbstractI18nManager
    events: AbstractEventsManager
    connections: AbstractConnectionsManager
    archives: AbstractArchivesManager

@dataclass(slots=True)
class ClientsContainer:
    """
    Clients of the external systems.
    """
    caches: AbstractCacheClient
    metrics: AbstractMetricsClient
    containers: AbstractContainersClient
    http: AbstractHttpClient
    github: AbstractRepositoriesClient
    socket: AbstractSocketClient

@dataclass(slots=True)
class RoutersMappersContainer:
    """
    Mappers between the schemas of the API and the DTOs.
    """
    attributes: AbstractAttributesRouterMapper
    auth: AbstractAuthRouterMapper
    files: AbstractFilesRouterMapper
    games: AbstractGamesRouterMapper
    loaders: AbstractLoadersRouterMapper
    logs: AbstractLogsRouterMapper
    metrics: AbstractMetricsRouterMapper
    roles: AbstractRolesRouterMapper
    servers: AbstractServersRouterMapper
    settings: AbstractSettingsRouterMapper
    users: AbstractUsersRouterMapper

@dataclass(slots=True)
class ServicesMappersContainer:
    """
    Mappers between the entities and the DTOs.
    """
    attributes: AbstractAttributesServiceMapper
    games: AbstractGamesServiceMapper
    loaders: AbstractLoadersServiceMapper
    logs: AbstractLogsServiceMapper
    metrics: AbstractMetricsServiceMapper
    roles: AbstractRolesServiceMapper
    servers: AbstractServersServiceMapper
    settings: AbstractSettingsServiceMapper
    users: AbstractUsersServiceMapper

@dataclass(slots=True)
class RepositoriesMappersContainer:
    """
    Mappers between the entities and the database models.
    """
    attributes: AbstractAttributesRepositoryMapper
    games: AbstractGamesRepositoryMapper
    loaders: AbstractLoadersRepositoryMapper
    roles: AbstractRolesRepositoryMapper
    servers: AbstractServersRepositoryMapper
    settings: AbstractSettingsRepositoryMapper
    users: AbstractUsersRepositoryMapper

@dataclass(slots=True)
class MappersContainer:
    """
    All mappers, grouped by the layer that uses them.
    """
    routers: RoutersMappersContainer
    services: ServicesMappersContainer
    repositories: RepositoriesMappersContainer

@dataclass(slots=True)
class ServicesContainer:
    """
    Services of the application.
    """
    attributes: AbstractAttributesService
    auth: AbstractAuthService
    files: AbstractFilesService
    games: AbstractGamesService
    loaders: AbstractLoadersService
    logs: AbstractLogsService
    metrics: AbstractMetricsService
    roles: AbstractRolesService
    servers: AbstractServersService
    settings: AbstractSettingsService
    users: AbstractUsersService

@dataclass(slots=True)
class RepositoriesContainer:
    """
    Repositories of the application.
    """
    attributes: AbstractAttributesRepository
    games: AbstractGamesRepository
    loaders: AbstractLoadersRepository
    roles: AbstractRolesRepository
    servers: AbstractServersRepository
    settings: AbstractSettingsRepository
    users: AbstractUsersRepository

@dataclass(slots=True)
class DatabaseContainer:
    """
    Repositories and the transactions manager that ties their changes together.
    """
    repositories: RepositoriesContainer
    transactions_manager: AbstractTransactionsManager

@dataclass(slots=True)
class ApplicationContainer:
    """
    Whole dependency graph of the application. It is built once at startup, and every object in it is shared.
    """
    logger: AbstractLogger
    hasher: AbstractHasher
    scheduler: AbstractScheduler
    queue: AbstractQueue
    deletion_queue: AbstractQueue
    managers: ManagersContainer
    clients: ClientsContainer
    mappers: MappersContainer
    services: ServicesContainer
    database: DatabaseContainer
    jobs: List[SchedulerJob]
