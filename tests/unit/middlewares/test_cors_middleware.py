#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from composition.middlewares.fastapi import setup_fastapi_cors_middleware
from domain.enums import EnvironmentEnum


def _preflight(environment: EnvironmentEnum, origin: str, method: str = "GET"):
    config = MagicMock()
    config.server.domain = "example.test"
    config.server.environment = environment
    app = FastAPI()
    setup_fastapi_cors_middleware(app=app, config=config)

    return TestClient(app).options("/", headers={"Origin": origin, "Access-Control-Request-Method": method})


@pytest.mark.parametrize("method", ["GET", "POST", "PUT", "PATCH", "DELETE"])
def test_every_method_of_the_api_is_allowed(method):
    assert _preflight(EnvironmentEnum.PRODUCTION, "https://example.test", method).status_code == 200


@pytest.mark.parametrize(
    ("environment", "origin", "status_code"),
    [
        (EnvironmentEnum.DEVELOPMENT, "https://ab-12.ngrok-free.app", 200),
        (EnvironmentEnum.DEVELOPMENT, "https://ab-12.ngrok-free.app.evil.test", 400),
        (EnvironmentEnum.PRODUCTION, "https://ab-12.ngrok-free.app", 400)
    ]
)
def test_tunnel_is_allowed_only_in_development(environment, origin, status_code):
    assert _preflight(environment, origin).status_code == status_code
