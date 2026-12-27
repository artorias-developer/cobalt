#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.loggers import AbstractLogger
from application.contracts.managers import AbstractConnectionsManager
from presentation.ws.fastapi.v1.managers import ConnectionsManager


def create_fastapi_connections_manager(
    logger: AbstractLogger
) -> AbstractConnectionsManager:
    """
    Creates the connection manager. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - logger: Logger of the application.

    Returns:
    - AbstractConnectionsManager: :class:`ConnectionsManager` that is ready to use.
    """
    return ConnectionsManager(
        logger=logger
    )