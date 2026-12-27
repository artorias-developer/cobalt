#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.loggers import AbstractLogger
from application.contracts.clients import AbstractHttpClient
from infrastructure.clients.http import AiohttpClient


def create_aiohttp_client(
    logger: AbstractLogger
) -> AbstractHttpClient:
    """
    Creates the Aiohttp client. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - logger: Logger of the application.

    Returns:
    - AbstractHttpClient: :class:`AiohttpClient` that is ready to use.
    """
    return AiohttpClient(
        logger=logger
    )
