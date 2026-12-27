#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.clients import AbstractCacheClient
from application.contracts.loggers import AbstractLogger
from infrastructure.clients import RedisClient
from infrastructure.configs import ApplicationConfig


def create_redis_client(
    config: ApplicationConfig,
    logger: AbstractLogger
) -> AbstractCacheClient:
    """
    Creates the Redis client. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.
    - logger: Logger of the application.

    Returns:
    - AbstractCacheClient: :class:`RedisClient` that is ready to use.
    """
    return RedisClient(
        redis_url=config.redis.url,
        logger=logger
    )
