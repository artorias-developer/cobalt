#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from presentation.contracts.http.mappers import (
    AbstractAttributesRouterMapper,
    AbstractGamesRouterMapper,
    AbstractLoadersRouterMapper,
    AbstractRolesRouterMapper,
    AbstractSettingsRouterMapper,
    AbstractAuthRouterMapper,
    AbstractLogsRouterMapper,
    AbstractMetricsRouterMapper,
    AbstractServersRouterMapper,
    AbstractUsersRouterMapper,
    AbstractFilesRouterMapper
)
from presentation.http.fastapi.v1.mappers import (
    AttributesRouterMapper,
    AuthRouterMapper,
    GamesRouterMapper,
    LoadersRouterMapper,
    LogsRouterMapper,
    MetricsRouterMapper,
    RolesRouterMapper,
    ServersRouterMapper,
    SettingsRouterMapper,
    UsersRouterMapper,
    FilesRouterMapper
)
from composition.dataclasses import RoutersMappersContainer


def create_fastapi_attributes_router_mapper() -> AbstractAttributesRouterMapper:
    """
    Creates the attributes router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractAttributesRouterMapper: :class:`AttributesRouterMapper` that is ready to use.
    """
    return AttributesRouterMapper()

def create_fastapi_auth_router_mapper() -> AbstractAuthRouterMapper:
    """
    Creates the auth router mapper. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractAuthRouterMapper: :class:`AuthRouterMapper` that is ready to use.
    """
    return AuthRouterMapper()

def create_fastapi_loaders_router_mapper() -> AbstractLoadersRouterMapper:
    """
    Creates the loaders router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractLoadersRouterMapper: :class:`LoadersRouterMapper` that is ready to use.
    """
    return LoadersRouterMapper()

def create_fastapi_games_router_mapper(
    loaders_mapper: AbstractLoadersRouterMapper
) -> AbstractGamesRouterMapper:
    """
    Creates the games router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - loaders_mapper: :class:`AbstractLoadersRouterMapper` for the conversions.

    Returns:
    - AbstractGamesRouterMapper: :class:`GamesRouterMapper` that is ready to use.
    """
    return GamesRouterMapper(
        loaders_mapper=loaders_mapper
    )

def create_fastapi_logs_router_mapper() -> AbstractLogsRouterMapper:
    """
    Creates the logs router mapper. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractLogsRouterMapper: :class:`LogsRouterMapper` that is ready to use.
    """
    return LogsRouterMapper()

def create_fastapi_metrics_router_mapper() -> AbstractMetricsRouterMapper:
    """
    Creates the metrics router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractMetricsRouterMapper: :class:`MetricsRouterMapper` that is ready to use.
    """
    return MetricsRouterMapper()

def create_fastapi_roles_router_mapper() -> AbstractRolesRouterMapper:
    """
    Creates the roles router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractRolesRouterMapper: :class:`RolesRouterMapper` that is ready to use.
    """
    return RolesRouterMapper()

def create_fastapi_servers_router_mapper(
    attributes_mapper: AbstractAttributesRouterMapper,
    games_mapper: AbstractGamesRouterMapper,
    loaders_mapper: AbstractLoadersRouterMapper
) -> AbstractServersRouterMapper:
    """
    Creates the servers router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - attributes_mapper: :class:`AbstractAttributesRouterMapper` for the conversions.
    - games_mapper: :class:`AbstractGamesRouterMapper` for the conversions.
    - loaders_mapper: :class:`AbstractLoadersRouterMapper` for the conversions.

    Returns:
    - AbstractServersRouterMapper: :class:`ServersRouterMapper` that is ready to use.
    """
    return ServersRouterMapper(
        attributes_mapper=attributes_mapper,
        games_mapper=games_mapper,
        loaders_mapper=loaders_mapper
    )

def create_fastapi_settings_router_mapper() -> AbstractSettingsRouterMapper:
    """
    Creates the settings router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractSettingsRouterMapper: :class:`SettingsRouterMapper` that is ready to use.
    """
    return SettingsRouterMapper()

def create_fastapi_users_router_mapper(
    roles_mapper: AbstractRolesRouterMapper,
    settings_mapper: AbstractSettingsRouterMapper
) -> AbstractUsersRouterMapper:
    """
    Creates the users router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - roles_mapper: :class:`AbstractRolesRouterMapper` for the conversions.
    - settings_mapper: :class:`AbstractSettingsRouterMapper` for the conversions.

    Returns:
    - AbstractUsersRouterMapper: :class:`UsersRouterMapper` that is ready to use.
    """
    return UsersRouterMapper(
        roles_mapper=roles_mapper,
        settings_mapper=settings_mapper
    )

def create_fastapi_files_router_mapper() -> AbstractFilesRouterMapper:
    """
    Creates the files router mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractFilesRouterMapper: :class:`FilesRouterMapper` that is ready to use.
    """
    return FilesRouterMapper()

def create_fastapi_routers_mappers() -> RoutersMappersContainer:
    """
    Creates the routers mappers. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - RoutersMappersContainer: :class:`RoutersMappersContainer` that is ready to use.
    """
    attributes_router_mapper = create_fastapi_attributes_router_mapper()

    auth_router_mapper = create_fastapi_auth_router_mapper()

    logs_router_mapper = create_fastapi_logs_router_mapper()

    metrics_router_mapper = create_fastapi_metrics_router_mapper()

    loaders_mapper = create_fastapi_loaders_router_mapper()

    games_router_mapper = create_fastapi_games_router_mapper(
        loaders_mapper=loaders_mapper
    )

    servers_router_mapper = create_fastapi_servers_router_mapper(
        attributes_mapper=attributes_router_mapper,
        games_mapper=games_router_mapper,
        loaders_mapper=loaders_mapper
    )

    roles_router_mapper = create_fastapi_roles_router_mapper()

    settings_router_mapper = create_fastapi_settings_router_mapper()

    users_router_mapper = create_fastapi_users_router_mapper(
        roles_mapper=roles_router_mapper,
        settings_mapper=settings_router_mapper
    )

    files_router_mapper = create_fastapi_files_router_mapper()

    return RoutersMappersContainer(
        attributes=attributes_router_mapper,
        auth=auth_router_mapper,
        files=files_router_mapper,
        games=games_router_mapper,
        loaders=loaders_mapper,
        logs=logs_router_mapper,
        metrics=metrics_router_mapper,
        roles=roles_router_mapper,
        servers=servers_router_mapper,
        settings=settings_router_mapper,
        users=users_router_mapper
    )
