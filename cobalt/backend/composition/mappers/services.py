#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.mappers import (
    AbstractAttributesServiceMapper,
    AbstractGamesServiceMapper,
    AbstractLoadersServiceMapper,
    AbstractRolesServiceMapper,
    AbstractSettingsServiceMapper,
    AbstractLogsServiceMapper,
    AbstractMetricsServiceMapper,
    AbstractServersServiceMapper,
    AbstractUsersServiceMapper
)
from application.mappers import (
    AttributesServiceMapper,
    GamesServiceMapper,
    LoadersServiceMapper,
    LogsServiceMapper,
    MetricsServiceMapper,
    RolesServiceMapper,
    ServersServiceMapper,
    SettingsServiceMapper,
    UsersServiceMapper
)
from composition.dataclasses import ServicesMappersContainer


def create_attributes_service_mapper() -> AbstractAttributesServiceMapper:
    """
    Creates the attributes service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractAttributesServiceMapper: :class:`AttributesServiceMapper` that is ready to use.
    """
    return AttributesServiceMapper()

def create_games_service_mapper(
    loaders_mapper: AbstractLoadersServiceMapper
) -> AbstractGamesServiceMapper:
    """
    Creates the games service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - loaders_mapper: :class:`AbstractLoadersServiceMapper` for the conversions.

    Returns:
    - AbstractGamesServiceMapper: :class:`GamesServiceMapper` that is ready to use.
    """
    return GamesServiceMapper(
        loaders_mapper=loaders_mapper
    )

def create_loaders_service_mapper() -> AbstractLoadersServiceMapper:
    """
    Creates the loaders service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractLoadersServiceMapper: :class:`LoadersServiceMapper` that is ready to use.
    """
    return LoadersServiceMapper()

def create_logs_service_mapper() -> AbstractLogsServiceMapper:
    """
    Creates the logs service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractLogsServiceMapper: :class:`LogsServiceMapper` that is ready to use.
    """
    return LogsServiceMapper()

def create_metrics_service_mapper() -> AbstractMetricsServiceMapper:
    """
    Creates the metrics service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractMetricsServiceMapper: :class:`MetricsServiceMapper` that is ready to use.
    """
    return MetricsServiceMapper()

def create_roles_service_mapper() -> AbstractRolesServiceMapper:
    """
    Creates the roles service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractRolesServiceMapper: :class:`RolesServiceMapper` that is ready to use.
    """
    return RolesServiceMapper()

def create_servers_service_mapper(
    attributes_mapper: AbstractAttributesServiceMapper,
    games_mapper: AbstractGamesServiceMapper,
    loaders_mapper: AbstractLoadersServiceMapper
) -> AbstractServersServiceMapper:
    """
    Creates the servers service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - attributes_mapper: :class:`AbstractAttributesServiceMapper` for the conversions.
    - games_mapper: :class:`AbstractGamesServiceMapper` for the conversions.
    - loaders_mapper: :class:`AbstractLoadersServiceMapper` for the conversions.

    Returns:
    - AbstractServersServiceMapper: :class:`ServersServiceMapper` that is ready to use.
    """
    return ServersServiceMapper(
        attributes_mapper=attributes_mapper,
        games_mapper=games_mapper,
        loaders_mapper=loaders_mapper
    )

def create_settings_service_mapper() -> AbstractSettingsServiceMapper:
    """
    Creates the settings service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - AbstractSettingsServiceMapper: :class:`SettingsServiceMapper` that is ready to use.
    """
    return SettingsServiceMapper()

def create_users_service_mapper(
    roles_mapper: AbstractRolesServiceMapper,
    settings_mapper: AbstractSettingsServiceMapper
) -> AbstractUsersServiceMapper:
    """
    Creates the users service mapper. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - roles_mapper: :class:`AbstractRolesServiceMapper` for the conversions.
    - settings_mapper: :class:`AbstractSettingsServiceMapper` for the conversions.

    Returns:
    - AbstractUsersServiceMapper: :class:`UsersServiceMapper` that is ready to use.
    """
    return UsersServiceMapper(
        roles_mapper=roles_mapper,
        settings_mapper=settings_mapper
    )

def create_services_mappers() -> ServicesMappersContainer:
    """
    Creates the services mappers. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - None.

    Returns:
    - ServicesMappersContainer: :class:`ServicesMappersContainer` that is ready to use.
    """
    loaders_service_mapper = create_loaders_service_mapper()

    games_service_mapper = create_games_service_mapper(
        loaders_mapper=loaders_service_mapper
    )

    attributes_service_mapper = create_attributes_service_mapper()

    logs_service_mapper = create_logs_service_mapper()

    metrics_service_mapper = create_metrics_service_mapper()

    servers_service_mapper = create_servers_service_mapper(
        attributes_mapper=attributes_service_mapper,
        games_mapper=games_service_mapper,
        loaders_mapper=loaders_service_mapper
    )

    roles_service_mapper = create_roles_service_mapper()

    settings_service_mapper = create_settings_service_mapper()

    users_service_mapper = create_users_service_mapper(
        roles_mapper=roles_service_mapper,
        settings_mapper=settings_service_mapper
    )

    return ServicesMappersContainer(
        attributes=attributes_service_mapper,
        games=games_service_mapper,
        loaders=loaders_service_mapper,
        logs=logs_service_mapper,
        metrics=metrics_service_mapper,
        roles=roles_service_mapper,
        servers=servers_service_mapper,
        settings=settings_service_mapper,
        users=users_service_mapper
    )
