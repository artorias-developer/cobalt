#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from os import environ, getenv
from pathlib import Path

from domain.enums import (
    LanguageEnum,
    EnvironmentEnum
)
from infrastructure.configs.application.dataclasses import (
    ApplicationConfig,
    ServerSettings,
    LoggerSettings,
    DatabaseSettings,
    RedisSettings,
    PrometheusSettings,
    SecuritySettings,
    I18nSettings,
    ContainersSettings
)


def get_application_config() -> ApplicationConfig:
    """
    Gets application config.

    Parameters:
    - None.

    Returns:
    - ApplicationConfig: :class:`ApplicationConfig` with the values of the environment variables.

    Raises:
    - KeyError: If a required environment variable is missing.
    """
    database_url = "postgresql+asyncpg://{user}:{password}@{host}:{port}/{db}".format(
        user=environ["POSTGRES_USER"],
        password=environ["POSTGRES_PASSWORD"],
        host=environ["POSTGRES_HOST"],
        port=environ["POSTGRES_PORT"],
        db=environ["POSTGRES_DB"]
    )

    redis_url = "redis://:{password}@{host}:{port}/{db}".format(
        password=environ["REDIS_PASSWORD"],
        host=environ["REDIS_HOST"],
        port=environ["REDIS_PORT"],
        db=environ["REDIS_DB"]
    )

    prometheus_url = "http://{host}:{port}".format(
        host=environ["PROMETHEUS_HOST"],
        port=environ["PROMETHEUS_PORT"]
    )

    if getenv("APP_ENVIRONMENT") == "dev":
        environment = EnvironmentEnum.DEVELOPMENT
    else:
        environment = EnvironmentEnum.PRODUCTION

    generated_dir = Path(__file__).parents[5] / "generated" / "backend"

    server = ServerSettings(
        host=environ["BACKEND_HOST"],
        port=int(environ["BACKEND_PORT"]),
        domain=environ["APP_DOMAIN"],
        host_containers_dir=Path(environ["HOST_CONTAINERS_ROOT"]),
        app_containers_dir=generated_dir / "containers",
        environment=environment
    )

    database = DatabaseSettings(
        url=database_url,
        pool_size=int(environ["POSTGRES_POOL_SIZE"]),
        pool_recycle=int(environ["POSTGRES_POOL_RECYCLE"]),
        pool_timeout=int(environ["POSTGRES_POOL_TIMEOUT"]),
        pool_pre_ping=getenv("POSTGRES_POOL_PRE_PING") == "1",
        echo=getenv("POSTGRES_ECHO") == "1",
        expire_on_commit=getenv("POSTGRES_EXPIRE_ON_COMMIT") == "1"
    )

    redis = RedisSettings(
        url=redis_url
    )

    prometheus = PrometheusSettings(
        url=prometheus_url
    )

    security = SecuritySettings(
        pepper=environ["APP_PEPPER"],
        bcrypt_rounds=int(environ["APP_BCRYPT_ROUNDS"]),
        admin_password=getenv("APP_ADMIN_PASSWORD")
    )

    logging = LoggerSettings(
        logger_name=environ["LOGGER_NAME"],
        format=environ["LOGGER_FORMAT"],
        date_fmt=environ["LOGGER_DATE_FMT"],
        max_size=int(environ["LOGGER_MAX_SIZE"]),
        backup_count=int(environ["LOGGER_BACKUP_COUNT"]),
        log_dir=generated_dir / "logs",
        log_file=environ["LOGGER_FILE"]
    )

    i18n = I18nSettings(
        locales_dir=Path(__file__).parents[3] / "infrastructure" / "locales" / "babel",
        domain="messages",
        default_language=LanguageEnum.EN
    )

    containers = ContainersSettings(
        socket_path=environ["CONTAINERS_SOCKET_PATH"],
        base_url=environ["CONTAINERS_BASE_URL"],
        cli_path=environ["CONTAINERS_CLI_PATH"]
    )

    return ApplicationConfig(
        server=server,
        database=database,
        redis=redis,
        prometheus=prometheus,
        containers=containers,
        logging=logging,
        security=security,
        i18n=i18n
    )
