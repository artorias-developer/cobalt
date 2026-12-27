#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy.ext.asyncio import async_sessionmaker

from domain.repositories import (
    AbstractAttributesRepository,
    AbstractGamesRepository,
    AbstractLoadersRepository,
    AbstractRolesRepository,
    AbstractServersRepository,
    AbstractSettingsRepository,
    AbstractUsersRepository
)
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.databases.mappers import (
    AbstractAttributesRepositoryMapper,
    AbstractGamesRepositoryMapper,
    AbstractLoadersRepositoryMapper,
    AbstractRolesRepositoryMapper,
    AbstractServersRepositoryMapper,
    AbstractSettingsRepositoryMapper,
    AbstractUsersRepositoryMapper
)
from infrastructure.databases.postgres.repositories import (
    AttributesRepository,
    GamesRepository,
    LoadersRepository,
    RolesRepository,
    ServersRepository,
    SettingsRepository,
    UsersRepository
)
from composition.dataclasses import (
    RepositoriesContainer,
    RepositoriesMappersContainer
)


def create_postgres_attributes_repository(
    async_session: async_sessionmaker,
    attributes_mapper: AbstractAttributesRepositoryMapper,
    logger: AbstractLogger
) -> AbstractAttributesRepository:
    """
    Creates the attributes repository. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - async_session: Factory of the database sessions.
    - attributes_mapper: :class:`AbstractAttributesRepositoryMapper` for the conversions.
    - logger: Logger of the application.

    Returns:
    - AbstractAttributesRepository: :class:`AttributesRepository` that is ready to use.
    """
    return AttributesRepository(
        async_session=async_session,
        attributes_mapper=attributes_mapper,
        logger=logger
    )

def create_postgres_games_repository(
    async_session: async_sessionmaker,
    games_mapper: AbstractGamesRepositoryMapper,
    logger: AbstractLogger
) -> AbstractGamesRepository:
    """
    Creates the games repository. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - async_session: Factory of the database sessions.
    - games_mapper: :class:`AbstractGamesRepositoryMapper` for the conversions.
    - logger: Logger of the application.

    Returns:
    - AbstractGamesRepository: :class:`GamesRepository` that is ready to use.
    """
    return GamesRepository(
        async_session=async_session,
        games_mapper=games_mapper,
        logger=logger
    )

def create_postgres_loaders_repository(
    async_session: async_sessionmaker,
    loaders_mapper: AbstractLoadersRepositoryMapper,
    logger: AbstractLogger
) -> AbstractLoadersRepository:
    """
    Creates the loaders repository. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - async_session: Factory of the database sessions.
    - loaders_mapper: :class:`AbstractLoadersRepositoryMapper` for the conversions.
    - logger: Logger of the application.

    Returns:
    - AbstractLoadersRepository: :class:`LoadersRepository` that is ready to use.
    """
    return LoadersRepository(
        async_session=async_session,
        loaders_mapper=loaders_mapper,
        logger=logger
    )

def create_postgres_roles_repository(
    async_session: async_sessionmaker,
    roles_mapper: AbstractRolesRepositoryMapper,
    logger: AbstractLogger
) -> AbstractRolesRepository:
    """
    Creates the roles repository. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - async_session: Factory of the database sessions.
    - roles_mapper: :class:`AbstractRolesRepositoryMapper` for the conversions.
    - logger: Logger of the application.

    Returns:
    - AbstractRolesRepository: :class:`RolesRepository` that is ready to use.
    """
    return RolesRepository(
        async_session=async_session,
        roles_mapper=roles_mapper,
        logger=logger
    )

def create_postgres_servers_repository(
    async_session: async_sessionmaker,
    servers_mapper: AbstractServersRepositoryMapper,
    logger: AbstractLogger
) -> AbstractServersRepository:
    """
    Creates the servers repository. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - async_session: Factory of the database sessions.
    - servers_mapper: :class:`AbstractServersRepositoryMapper` for the conversions.
    - logger: Logger of the application.

    Returns:
    - AbstractServersRepository: :class:`ServersRepository` that is ready to use.
    """
    return ServersRepository(
        async_session=async_session,
        servers_mapper=servers_mapper,
        logger=logger
    )

def create_postgres_settings_repository(
    async_session: async_sessionmaker,
    settings_mapper: AbstractSettingsRepositoryMapper,
    logger: AbstractLogger
) -> AbstractSettingsRepository:
    """
    Creates the settings repository. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - async_session: Factory of the database sessions.
    - settings_mapper: :class:`AbstractSettingsRepositoryMapper` for the conversions.
    - logger: Logger of the application.

    Returns:
    - AbstractSettingsRepository: :class:`SettingsRepository` that is ready to use.
    """
    return SettingsRepository(
        async_session=async_session,
        settings_mapper=settings_mapper,
        logger=logger
    )

def create_postgres_users_repository(
    async_session: async_sessionmaker,
    users_mapper: AbstractUsersRepositoryMapper,
    logger: AbstractLogger
) -> AbstractUsersRepository:
    """
    Creates the users repository. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - async_session: Factory of the database sessions.
    - users_mapper: :class:`AbstractUsersRepositoryMapper` for the conversions.
    - logger: Logger of the application.

    Returns:
    - AbstractUsersRepository: :class:`UsersRepository` that is ready to use.
    """
    return UsersRepository(
        async_session=async_session,
        users_mapper=users_mapper,
        logger=logger
    )

def create_postgres_repositories(
    session_factory: async_sessionmaker,
    mappers: RepositoriesMappersContainer,
    logger: AbstractLogger
) -> RepositoriesContainer:
    """
    Creates the application repositories. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - session_factory: Factory of the database sessions.
    - mappers: :class:`RepositoriesMappersContainer` with the mappers.
    - logger: Logger of the application.

    Returns:
    - RepositoriesContainer: :class:`RepositoriesContainer` that is ready to use.
    """
    attributes_repository = create_postgres_attributes_repository(
        async_session=session_factory,
        attributes_mapper=mappers.attributes,
        logger=logger
    )

    games_repository = create_postgres_games_repository(
        async_session=session_factory,
        games_mapper=mappers.games,
        logger=logger
    )

    loaders_repository = create_postgres_loaders_repository(
        async_session=session_factory,
        loaders_mapper=mappers.loaders,
        logger=logger
    )

    roles_repository = create_postgres_roles_repository(
        async_session=session_factory,
        roles_mapper=mappers.roles,
        logger=logger
    )

    servers_repository = create_postgres_servers_repository(
        async_session=session_factory,
        servers_mapper=mappers.servers,
        logger=logger
    )

    settings_repository = create_postgres_settings_repository(
        async_session=session_factory,
        settings_mapper=mappers.settings,
        logger=logger
    )

    users_repository = create_postgres_users_repository(
        async_session=session_factory,
        users_mapper=mappers.users,
        logger=logger
    )

    return RepositoriesContainer(
        attributes=attributes_repository,
        games=games_repository,
        loaders=loaders_repository,
        roles=roles_repository,
        servers=servers_repository,
        settings=settings_repository,
        users=users_repository
    )
