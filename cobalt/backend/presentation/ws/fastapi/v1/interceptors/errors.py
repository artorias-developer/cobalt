#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Callable, Tuple, Dict, Type, Any, Optional

from fastapi import WebSocket, status
from pydantic import ValidationError as PydanticValidationError
from starlette.websockets import WebSocketState

from domain.exceptions import (
    BaseError,
    UnexpectedError,
    ValidationError,
    AuthenticationError,
    PermissionsError,
    NotFoundError,
    ConflictError
)
from application.contracts.loggers import AbstractLogger
from application.contracts.interceptors import AbstractInterceptor
from application.contracts.managers import AbstractI18nManager
from presentation.ws.shared import WebSocketStatusCodesEnum


EXCEPTION_TO_WS_STATUS: Dict[Type[BaseError], int] = {
    UnexpectedError: WebSocketStatusCodesEnum.WS_1011_INTERNAL_SERVER_ERROR,
    ValidationError: WebSocketStatusCodesEnum.WS_4400_BAD_REQUEST,
    AuthenticationError: WebSocketStatusCodesEnum.WS_4401_UNAUTHORIZED,
    PermissionsError: WebSocketStatusCodesEnum.WS_4403_FORBIDDEN,
    NotFoundError: WebSocketStatusCodesEnum.WS_4404_NOT_FOUND,
    ConflictError: WebSocketStatusCodesEnum.WS_4409_CONFLICT
}

class WsErrorsInterceptor(AbstractInterceptor):
    """
    Turns the errors of a WebSocket event into an error message to its connection, the connection stays open.
    """
    i18n_manager: AbstractI18nManager
    logger: AbstractLogger

    def __init__(
        self,
        i18n_manager: AbstractI18nManager,
        logger: AbstractLogger
    ):
        self.i18n_manager = i18n_manager
        self.logger = logger

    def _get_ws_error(
        self,
        error: Exception
    ) -> Tuple[int, str]:
        """
        Maps exception to WS status code and error message.

        Parameters:
        - error: Exception to process.

        Returns:
        - Tuple: WS status code and error message.
        """
        if isinstance(error, BaseError):
            error_type = type(error)
            status_code = EXCEPTION_TO_WS_STATUS.get(error_type)

            if status_code is None:
                self.logger.warning(f"BaseError subclass {error_type.__name__} not mapped to WS status.")
                status_code = status.WS_1011_INTERNAL_ERROR

            if isinstance(error, UnexpectedError):
                self.logger.exception("Unexpected error occurred:")

            message = self.i18n_manager.gettext(error.error_message).format(**error.kwargs)
            return status_code, message

        elif isinstance(error, PydanticValidationError):
            status_code = WebSocketStatusCodesEnum.WS_4400_BAD_REQUEST

            # Pydantic's own text is technical and names internal classes.
            field = ".".join(str(part) for part in error.errors()[0]["loc"])

            return status_code, self.i18n_manager.gettext('Invalid value of the "{field}" field').format(field=field)

        self.logger.exception("Unhandled exception occurred:")
        return status.WS_1011_INTERNAL_ERROR, self.i18n_manager.gettext("Internal server error")

    async def dispatch(
        self,
        call_next: Callable,
        *args: Any,
        **kwargs: Any
    ) -> None:
        """
        Dispatches a request and handles errors.

        Parameters:
        - call_next: Async callable that processes the WebSockets connection.
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        try:
            await call_next()
        except Exception as e:
            code, message = self._get_ws_error(
                error=e
            )

            websocket: Optional[WebSocket] = kwargs.get("websocket")

            if not websocket:
                return

            if websocket.client_state != WebSocketState.CONNECTED:
                return

            await websocket.send_json({
                "type": "error",
                "code": code,
                "data": message
            })