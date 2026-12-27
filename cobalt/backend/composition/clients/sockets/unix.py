#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.clients import AbstractSocketClient
from infrastructure.clients import UnixSocketClient
from infrastructure.configs import ApplicationConfig


def create_unix_socket_client(
    config: ApplicationConfig
) -> AbstractSocketClient:
    """
    Creates the Aiohttp client. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.

    Returns:
    - AbstractHttpClient: :class:`UnixSocketClient` that is ready to use.
    """
    return UnixSocketClient(
        socket_path=config.containers.socket_path,
        base_url=config.containers.base_url
    )
