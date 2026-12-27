#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.loggers import AbstractLogger
from application.contracts.clients import (
    AbstractMetricsClient,
    AbstractHttpClient
)
from infrastructure.clients import PrometheusClient
from infrastructure.configs import ApplicationConfig


def create_prometheus_client(
    config: ApplicationConfig,
    http_client: AbstractHttpClient,
    logger: AbstractLogger
) -> AbstractMetricsClient:
    """
    Creates the Prometheus client. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.
    - http_client: :class:`AbstractHttpClient`.
    - logger: Logger of the application.

    Returns:
    - AbstractMetricsClient: :class:`PrometheusClient` that is ready to use.
    """
    return PrometheusClient(
        base_url=config.prometheus.url,
        http_client=http_client,
        logger=logger
    )
