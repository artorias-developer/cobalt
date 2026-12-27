#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.loggers import AbstractLogger
from presentation.ws.fastapi.v1.interceptors import WsErrorsInterceptor
from composition.dataclasses import ManagersContainer


def setup_fastapi_ws_errors_interceptor(
    managers: ManagersContainer,
    logger: AbstractLogger
) -> None:
    """
    Adds the WebSocket errors interceptor.

    Parameters:
    - managers: Managers of the application.
    - logger: Logger of the application.

    Returns:
    - None.
    """
    errors_interceptor = WsErrorsInterceptor(
        i18n_manager=managers.i18n,
        logger=logger
    )

    managers.events.add_interceptor(
        errors_interceptor
    )

def setup_fastapi_interceptors(
    managers: ManagersContainer,
    logger: AbstractLogger
) -> None:
    """
    Adds all interceptors.

    Parameters:
    - managers: Managers of the application.
    - logger: Logger of the application.

    Returns:
    - None.
    """
    setup_fastapi_ws_errors_interceptor(
        managers=managers,
        logger=logger
    )
