#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.requests import Request

from domain.exceptions import UnexpectedError
from application.contracts.loggers import AbstractLogger
from application.contracts.services import AbstractAuthService
from presentation.shared import CookieConstants


class HttpAuthMiddleware:
    """
    Finds the user of the session cookie. It does not reject anything itself: the routers do, see
    :meth:`HttpBaseRouter.session_required`.
    """
    app: ASGIApp
    auth_service: AbstractAuthService
    logger: AbstractLogger

    def __init__(
        self,
        app: ASGIApp,
        auth_service: AbstractAuthService,
        logger: AbstractLogger
    ):
        self.app = app
        self.auth_service = auth_service
        self.logger = logger

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send
    ) -> None:
        """
        Authenticates user via session cookie and stores it in request state.

        Parameters:
        - scope: Description of the connection from the ASGI server.
        - receive: Function that reads the next ASGI message.
        - send: Function that sends an ASGI message.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the session cannot be checked (Redis or the database is down). The user is not treated as
          signed out: the session may still be valid.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope)
        session_id = request.cookies.get(CookieConstants.SESSION_KEY)

        if not session_id:
            await self.app(scope, receive, send)
            return

        try:
            user = await self.auth_service.get_session_user(
                session_id=session_id
            )
        except Exception as e:
            self.logger.exception("Error while checking the session:")
            raise UnexpectedError("The session could not be checked, try again later") from e

        if user:
            request.state.user = user

        await self.app(scope, receive, send)