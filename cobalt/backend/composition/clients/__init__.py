#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.loggers import AbstractLogger
from infrastructure.configs import ApplicationConfig
from composition.dataclasses import ClientsContainer

from .caches import create_redis_client
from .containers import create_docker_client
from .metrics import create_prometheus_client
from .http import create_aiohttp_client
from .repositories import create_github_client
from .sockets import create_unix_socket_client

__all__ = [
    "create_clients_container"
]


def create_clients_container(
    config: ApplicationConfig,
    logger: AbstractLogger
) -> ClientsContainer:
    """
    Creates the application clients container. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.
    - logger: Logger of the application.

    Returns:
    - ClientsContainer: :class:`ClientsContainer` that is ready to use.
    """
    http_client = create_aiohttp_client(
        logger=logger
    )

    github_client = create_github_client(
        http_client=http_client,
        logger=logger
    )

    cache_client = create_redis_client(
        config=config,
        logger=logger
    )

    metrics_client = create_prometheus_client(
        config=config,
        http_client=http_client,
        logger=logger
    )

    socket_client = create_unix_socket_client(
        config=config
    )

    containers_client = create_docker_client(
        config=config,
        socket_client=socket_client
    )

    return ClientsContainer(
        caches=cache_client,
        metrics=metrics_client,
        containers=containers_client,
        http=http_client,
        github=github_client,
        socket=socket_client
    )