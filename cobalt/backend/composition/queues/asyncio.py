#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.loggers import AbstractLogger
from application.contracts.queues import AbstractQueue
from infrastructure.queues import AsyncioQueue


def create_asyncio_queue(
    logger: AbstractLogger
) -> AbstractQueue:
    """
    Creates the Asyncio queue. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - logger: Logger of the application.

    Returns:
    - AbstractQueue: :class:`AsyncioQueue` that is ready to use.
    """
    return AsyncioQueue(
        max_workers=1,
        logger=logger
    )
