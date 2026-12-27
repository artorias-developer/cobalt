#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.websockets import WebSocket

from application.contracts.services import AbstractAuthService
from presentation.shared import CookieConstants
from presentation.ws.shared import WebSocketStatusCodesEnum


class WsAuthMiddleware:
    """
    Finds the user of the session cookie of a WebSocket connection.
    """
    app: ASGIApp
    auth_service: AbstractAuthService

    def __init__(
        self,
        app: ASGIApp,
        auth_service: AbstractAuthService
    ):
        self.app = app
        self.auth_service = auth_service

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send
    ) -> None:
        """
        Authenticates user via session cookie and stores it in websocket state.

        If the session cannot be checked (Redis or the database is down), the handshake is rejected without the "invalid
        session" code, so the client keeps trying instead of logging out.

        Parameters:
        - scope: Description of the connection from the ASGI server.
        - receive: Function that reads the next ASGI message.
        - send: Function that sends an ASGI message.

        Returns:
        - None.
        """
        if scope["type"] != "websocket":
            await self.app(scope, receive, send)
            return

        websocket = WebSocket(scope, receive, send)
        session_id = websocket.cookies.get(CookieConstants.SESSION_KEY)

        if not session_id:
            await self.app(scope, receive, send)
            return

        try:
            user = await self.auth_service.get_session_user(
                session_id=session_id
            )
        except Exception:
            await websocket.close(
                code=WebSocketStatusCodesEnum.WS_1011_INTERNAL_SERVER_ERROR
            )
            return

        if user:
            scope["state"]["user"] = user

        await self.app(scope, receive, send)