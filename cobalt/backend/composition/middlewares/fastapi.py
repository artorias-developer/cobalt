#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.cors import CORSMiddleware

from domain.enums import EnvironmentEnum
from application.contracts.loggers import AbstractLogger
from application.contracts.managers import AbstractI18nManager
from application.contracts.services import AbstractAuthService
from infrastructure.configs import ApplicationConfig
from presentation.http.fastapi.v1.middlewares import (
    HttpErrorsMiddleware,
    HttpAuthMiddleware,
    HttpLocaleMiddleware,
    HttpValidationMiddleware
)
from presentation.ws.fastapi.v1.middlewares import (
    WsAuthMiddleware,
    WsLocaleMiddleware
)
from composition.dataclasses import (
    ManagersContainer,
    ServicesContainer
)

# The list of allowed origins is compared exactly, a wildcard for the subdomain needs a regular expression.
_DEVELOPMENT_TUNNEL_ORIGIN_REGEX = r"https://[a-z0-9-]+\.ngrok-free\.app"


def setup_fastapi_trusted_host_middleware(
    app: FastAPI,
    config: ApplicationConfig
) -> None:
    """
    Adds the check of the host name, requests with other names are rejected.

    Parameters:
    - app: FastAPI application.
    - config: :class:`ApplicationConfig` of the application.

    Returns:
    - None.
    """
    allowed_hosts = [
        config.server.domain,
        f"*.{config.server.domain}",
    ]

    if config.server.environment == EnvironmentEnum.DEVELOPMENT:
        allowed_hosts.extend([
            "localhost",
            "127.0.0.1",
            "[::1]",
            "*.ngrok-free.app"
        ])

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=allowed_hosts
    )

def setup_fastapi_cors_middleware(
    app: FastAPI,
    config: ApplicationConfig
) -> None:
    """
    Adds the CORS middleware.

    Parameters:
    - app: FastAPI application.
    - config: :class:`ApplicationConfig` of the application.

    Returns:
    - None.
    """
    allowed_origins = [
        f"http://{config.server.domain}",
        f"https://{config.server.domain}",
        f"https://dashboard.{config.server.domain}",
        f"https://admin.{config.server.domain}",
    ]

    allowed_origin_regex = None

    if config.server.environment == EnvironmentEnum.DEVELOPMENT:
        allowed_origins.extend([
            "http://localhost",
            "http://127.0.0.1"
        ])
        allowed_origin_regex = _DEVELOPMENT_TUNNEL_ORIGIN_REGEX

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_origin_regex=allowed_origin_regex,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["*"],
    )

def setup_fastapi_http_errors_middleware(
    app: FastAPI,
    i18n_manager: AbstractI18nManager,
    logger: AbstractLogger
) -> None:
    """
    Adds the HTTP errors middleware. The one added last runs first.

    Parameters:
    - app: FastAPI application.
    - i18n_manager: :class:`AbstractI18nManager`.
    - logger: Logger of the application.

    Returns:
    - None.
    """
    app.add_middleware(
        HttpErrorsMiddleware,
        i18n_manager=i18n_manager,
        logger=logger
    )

def setup_fastapi_http_locale_middleware(
    app: FastAPI,
    i18n_manager: AbstractI18nManager
) -> None:
    """
    Adds the HTTP locale middleware. The one added last runs first.

    Parameters:
    - app: FastAPI application.
    - i18n_manager: :class:`AbstractI18nManager`.

    Returns:
    - None.
    """
    app.add_middleware(
        HttpLocaleMiddleware,
        i18n_manager=i18n_manager
    )

def setup_fastapi_http_auth_middleware(
    app: FastAPI,
    auth_service: AbstractAuthService,
    logger: AbstractLogger
) -> None:
    """
    Adds the HTTP auth middleware. The one added last runs first.

    Parameters:
    - app: FastAPI application.
    - auth_service: :class:`AbstractAuthService`.
    - logger: Logger of the application.

    Returns:
    - None.
    """
    app.add_middleware(
        HttpAuthMiddleware,
        auth_service=auth_service,
        logger=logger
    )

def setup_fastapi_http_validation_middleware(
    app: FastAPI,
    i18n_manager: AbstractI18nManager,
    logger: AbstractLogger
) -> None:
    """
    Adds the HTTP validation middleware. The one added last runs first.

    Parameters:
    - app: FastAPI application.
    - i18n_manager: :class:`AbstractI18nManager`.
    - logger: Logger of the application.

    Returns:
    - None.
    """
    handler = HttpValidationMiddleware(
        i18n_manager=i18n_manager,
        logger=logger
    )

    app.exception_handler(RequestValidationError)(handler.dispatch)

def setup_fastapi_ws_locale_middleware(
    app: FastAPI,
    i18n_manager: AbstractI18nManager
) -> None:
    """
    Adds the WebSocket locale middleware. The one added last runs first.

    Parameters:
    - app: FastAPI application.
    - i18n_manager: :class:`AbstractI18nManager`.

    Returns:
    - None.
    """
    app.add_middleware(
        WsLocaleMiddleware,
        i18n_manager=i18n_manager
    )

def setup_fastapi_ws_auth_middleware(
    app: FastAPI,
    auth_service: AbstractAuthService
) -> None:
    """
    Adds the WebSocket auth middleware. The one added last runs first.

    Parameters:
    - app: FastAPI application.
    - auth_service: :class:`AbstractAuthService`.

    Returns:
    - None.
    """
    app.add_middleware(
        WsAuthMiddleware,
        auth_service=auth_service
    )

def setup_fastapi_middlewares(
    app: FastAPI,
    config: ApplicationConfig,
    services: ServicesContainer,
    managers: ManagersContainer,
    logger: AbstractLogger
) -> None:
    """
    Adds all middlewares.

    Parameters:
    - app: FastAPI application.
    - config: :class:`ApplicationConfig` of the application.
    - services: Services of the application.
    - managers: Managers of the application.
    - logger: Logger of the application.

    Returns:
    - None.
    """
    setup_fastapi_http_auth_middleware(
        app=app,
        auth_service=services.auth,
        logger=logger
    )

    setup_fastapi_http_locale_middleware(
        app=app,
        i18n_manager=managers.i18n
    )

    setup_fastapi_http_errors_middleware(
        app=app,
        i18n_manager=managers.i18n,
        logger=logger
    )

    setup_fastapi_cors_middleware(
        app=app,
        config=config
    )

    setup_fastapi_trusted_host_middleware(
        app=app,
        config=config
    )

    setup_fastapi_http_validation_middleware(
        app=app,
        i18n_manager=managers.i18n,
        logger=logger
    )

    setup_fastapi_ws_auth_middleware(
        app=app,
        auth_service=services.auth
    )

    setup_fastapi_ws_locale_middleware(
        app=app,
        i18n_manager=managers.i18n
    )
