#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.requests import HTTPConnection

from domain.enums import LanguageEnum
from application.contracts.managers import AbstractI18nManager
from presentation.shared import CookieConstants


class WsLocaleMiddleware:
    """
    Activates the language of the user for the messages of a WebSocket connection.
    """
    app: ASGIApp
    i18n_manager: AbstractI18nManager

    def __init__(
        self,
        app: ASGIApp,
        i18n_manager: AbstractI18nManager
    ):
        self.app = app
        self.i18n_manager = i18n_manager

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send
    ) -> None:
        """
        Activates the language of the user, or of the language cookie before the sign-in.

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

        language = self.i18n_manager.get_default_language()
        user = scope.get("state", {}).get("user")

        if user:
            try:
                language = LanguageEnum(user.settings.language)
            except (ValueError, TypeError, AttributeError):
                pass
        else:
            connection = HTTPConnection(scope)
            cookie_language = connection.cookies.get(CookieConstants.LANGUAGE_KEY)

            if cookie_language:
                try:
                    language = LanguageEnum(cookie_language)
                except ValueError:
                    pass

        self.i18n_manager.activate(language)
        scope["state"]["language"] = language

        await self.app(scope, receive, send)