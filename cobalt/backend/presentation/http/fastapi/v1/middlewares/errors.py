#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Tuple, Dict, Type

from fastapi import status
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Scope, Receive, Send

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
from application.contracts.managers import AbstractI18nManager


EXCEPTION_TO_HTTP_STATUS: Dict[Type[BaseError], int] = {
    UnexpectedError: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ValidationError: status.HTTP_400_BAD_REQUEST,
    AuthenticationError: status.HTTP_401_UNAUTHORIZED,
    PermissionsError: status.HTTP_403_FORBIDDEN,
    NotFoundError: status.HTTP_404_NOT_FOUND,
    ConflictError: status.HTTP_409_CONFLICT,
}

class HttpErrorsMiddleware:
    """
    Turns the errors of the application into answers with a status and a translated message, see :class:`BaseError`.
    """
    app: ASGIApp
    i18n_manager: AbstractI18nManager
    logger: AbstractLogger

    def __init__(
        self,
        app: ASGIApp,
        i18n_manager: AbstractI18nManager,
        logger: AbstractLogger
    ):
        self.app = app
        self.i18n_manager = i18n_manager
        self.logger = logger

    def get_http_error(
        self,
        error: Exception
    ) -> Tuple[int, str]:
        """
        Maps exception to HTTP status code and error message.

        Parameters:
        - error: Exception to process.

        Returns:
        - Tuple: HTTP status code and error message.
        """
        if isinstance(error, BaseError):
            error_type = type(error)
            status_code = EXCEPTION_TO_HTTP_STATUS.get(error_type)

            if status_code is None:
                self.logger.warning(f"BaseError subclass {error_type.__name__} not mapped to HTTP status.")
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR

            if isinstance(error, UnexpectedError):
                self.logger.exception("Unexpected error occurred:")

            message = self.i18n_manager.gettext(error.error_message).format(**error.kwargs)
            return status_code, message

        self.logger.exception("Unhandled exception occurred:")
        return status.HTTP_500_INTERNAL_SERVER_ERROR, self.i18n_manager.gettext("Internal server error")

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send
    ) -> None:
        """
        Processes an ASGI request and handles errors.

        Parameters:
        - scope: ASGI connection scope.
        - receive: Callable to receive ASGI events.
        - send: Callable to send ASGI events.

        Returns:
        - None.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        response_started = False

        async def send_wrapper(event) -> None:
            """
            Notes that the response has started: after that an error cannot be answered with another status.

            Parameters:
            - event: ASGI message.

            Returns:
            - None.
            """
            nonlocal response_started

            if event["type"] == "http.response.start":
                response_started = True

            await send(event)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as e:
            # The status is already sent, the only thing left is to break off the response.
            if response_started:
                self.logger.exception("Error occurred mid-stream, response already started:")
                raise

            code, message = self.get_http_error(
                error=e
            )

            response = JSONResponse(
                status_code=code,
                content={
                    "message": message
                }
            )

            await response(scope, receive, send)