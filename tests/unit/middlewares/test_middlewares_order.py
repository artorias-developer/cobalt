#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Order of the middlewares: the language is chosen after the user is known.
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI, WebSocket
from fastapi.testclient import TestClient

from composition.middlewares.fastapi import setup_fastapi_middlewares
from domain.enums import EnvironmentEnum, LanguageEnum
from presentation.shared import CookieConstants

from helpers.factories import make_user_dto


@pytest.fixture
def client(auth_service_mock, i18n_manager, logger) -> TestClient:
    config = MagicMock()
    config.server.domain = "testserver"
    config.server.environment = EnvironmentEnum.PRODUCTION
    i18n_manager.get_default_language.return_value = LanguageEnum.EN
    auth_service_mock.get_session_user.return_value = make_user_dto(user_id=2, language=LanguageEnum.UK)
    app = FastAPI()

    @app.get("/ping")
    async def ping():
        return "pong"

    @app.websocket("/ws")
    async def websocket(connection: WebSocket):
        await connection.accept()
        await connection.close()

    setup_fastapi_middlewares(
        app=app,
        config=config,
        services=SimpleNamespace(auth=auth_service_mock),
        managers=SimpleNamespace(i18n=i18n_manager),
        logger=logger
    )

    return TestClient(app, cookies={CookieConstants.SESSION_KEY: "session"})


def test_http_messages_use_the_language_of_the_user(client, i18n_manager):
    client.get("/ping")

    i18n_manager.activate.assert_called_once_with(LanguageEnum.UK)


def test_ws_messages_use_the_language_of_the_user(client, i18n_manager):
    with client.websocket_connect("/ws"):
        pass

    i18n_manager.activate.assert_called_once_with(LanguageEnum.UK)
