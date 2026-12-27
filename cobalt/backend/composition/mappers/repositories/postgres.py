#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from infrastructure.contracts.databases.mappers import (
    AbstractAttributesRepositoryMapper,
    AbstractGamesRepositoryMapper,
    AbstractLoadersRepositoryMapper,
    AbstractRolesRepositoryMapper,
    AbstractServersRepositoryMapper,
    AbstractSettingsRepositoryMapper,
    AbstractUsersRepositoryMapper
)
from infrastructure.databases.postgres.mappers import (
    AttributesRepositoryMapper,
    GamesRepositoryMapper,
    LoadersRepositoryMapper,
    RolesRepositoryMapper,
    ServersRepositoryMapper,
    SettingsRepositoryMapper,
    UsersRepositoryMapper
)
from composition.dataclasses import RepositoriesMappersContainer


def create_postgres_attributes_repository_mapper() -> AbstractAttributesRepositoryMapper:
    """
    Creates the attributes repository mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractAttributesRepositoryMapper: :class:`AttributesRepositoryMapper` that is ready to use.
    """
    return AttributesRepositoryMapper()

def create_postgres_games_repository_mapper(
    loaders_mapper: AbstractLoadersRepositoryMapper
) -> AbstractGamesRepositoryMapper:
    """
    Creates the games repository mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - loaders_mapper: :class:`AbstractLoadersRepositoryMapper` for the conversions.

    Returns:
    - AbstractGamesRepositoryMapper: :class:`GamesRepositoryMapper` that is ready to use.
    """
    return GamesRepositoryMapper(
        loaders_mapper=loaders_mapper
    )

def create_postgres_loaders_repository_mapper() -> AbstractLoadersRepositoryMapper:
    """
    Creates the loaders repository mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractLoadersRepositoryMapper: :class:`LoadersRepositoryMapper` that is ready to use.
    """
    return LoadersRepositoryMapper()

def create_postgres_roles_repository_mapper() -> AbstractRolesRepositoryMapper:
    """
    Creates the roles repository mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractRolesRepositoryMapper: :class:`RolesRepositoryMapper` that is ready to use.
    """
    return RolesRepositoryMapper()

def create_postgres_servers_repository_mapper(
    attributes_mapper: AbstractAttributesRepositoryMapper,
    games_mapper: AbstractGamesRepositoryMapper,
    loaders_mapper: AbstractLoadersRepositoryMapper
) -> AbstractServersRepositoryMapper:
    """
    Creates the servers repository mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - attributes_mapper: :class:`AbstractAttributesRepositoryMapper` for the conversions.
    - games_mapper: :class:`AbstractGamesRepositoryMapper` for the conversions.
    - loaders_mapper: :class:`AbstractLoadersRepositoryMapper` for the conversions.

    Returns:
    - AbstractServersRepositoryMapper: :class:`ServersRepositoryMapper` that is ready to use.
    """
    return ServersRepositoryMapper(
        attributes_mapper=attributes_mapper,
        games_mapper=games_mapper,
        loaders_mapper=loaders_mapper
    )

def create_postgres_settings_repository_mapper() -> AbstractSettingsRepositoryMapper:
    """
    Creates the settings repository mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractSettingsRepositoryMapper: :class:`SettingsRepositoryMapper` that is ready to use.
    """
    return SettingsRepositoryMapper()

def create_postgres_users_repository_mapper(
    roles_mapper: AbstractRolesRepositoryMapper,
    settings_mapper: AbstractSettingsRepositoryMapper
) -> AbstractUsersRepositoryMapper:
    """
    Creates the users repository mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - roles_mapper: :class:`AbstractRolesRepositoryMapper` for the conversions.
    - settings_mapper: :class:`AbstractSettingsRepositoryMapper` for the conversions.

    Returns:
    - AbstractUsersRepositoryMapper: :class:`UsersRepositoryMapper` that is ready to use.
    """
    return UsersRepositoryMapper(
        roles_mapper=roles_mapper,
        settings_mapper=settings_mapper
    )

def create_postgres_repositories_mappers() -> RepositoriesMappersContainer:
    """
    Creates the repositories mappers. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - RepositoriesMappersContainer: :class:`RepositoriesMappersContainer` that is ready to use.
    """
    loaders_repository_mapper = create_postgres_loaders_repository_mapper()

    games_repository_mapper = create_postgres_games_repository_mapper(
        loaders_mapper=loaders_repository_mapper
    )

    attributes_repository_mapper = create_postgres_attributes_repository_mapper()

    servers_repository_mapper = create_postgres_servers_repository_mapper(
        attributes_mapper=attributes_repository_mapper,
        games_mapper=games_repository_mapper,
        loaders_mapper=loaders_repository_mapper
    )

    roles_repository_mapper = create_postgres_roles_repository_mapper()

    settings_repository_mapper = create_postgres_settings_repository_mapper()

    users_repository_mapper = create_postgres_users_repository_mapper(
        roles_mapper=roles_repository_mapper,
        settings_mapper=settings_repository_mapper
    )

    return RepositoriesMappersContainer(
        attributes=attributes_repository_mapper,
        games=games_repository_mapper,
        loaders=loaders_repository_mapper,
        roles=roles_repository_mapper,
        servers=servers_repository_mapper,
        settings=settings_repository_mapper,
        users=users_repository_mapper
    )
