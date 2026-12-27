#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from domain.enums import (
    LanguageEnum,
    EnvironmentEnum
)


@dataclass(slots=True)
class ServerSettings:
    """
    Address of the dashboard and the directories of the game servers. The directory has two paths: the one inside the
    backend container and the one on the host, which Docker needs for the volumes.
    """
    host: str
    port: int
    domain: str
    host_containers_dir: Path
    app_containers_dir: Path
    environment: EnvironmentEnum

@dataclass(slots=True)
class LoggerSettings:
    """
    Format of the logs and the file they are written to.
    """
    logger_name: str
    format: str
    date_fmt: str
    max_size: int
    backup_count: int
    log_dir: Path
    log_file: str

@dataclass(slots=True)
class DatabaseSettings:
    """
    Postgres connection and its pool.
    """
    url: str
    pool_size: int
    pool_recycle: int
    pool_timeout: int
    pool_pre_ping: bool
    echo: bool
    expire_on_commit: bool

@dataclass(slots=True)
class RedisSettings:
    """
    Redis connection.
    """
    url: str

@dataclass(slots=True)
class PrometheusSettings:
    """
    Prometheus address.
    """
    url: str

@dataclass(slots=True)
class SecuritySettings:
    """
    Password hashing and the password of the first admin user.
    """
    pepper: str
    bcrypt_rounds: int
    admin_password: Optional[str]

@dataclass(slots=True)
class I18nSettings:
    """
    Translations and the language used without a user setting.
    """
    locales_dir: Path
    domain: str
    default_language: LanguageEnum

@dataclass(slots=True)
class ContainersSettings:
    """
    Connection to the Docker Engine and the path of its command line client, which builds the images.
    """
    socket_path: str
    base_url: str
    cli_path: str

@dataclass(slots=True)
class ApplicationConfig:
    """
    Configuration of the application, read from the environment variables once at startup.
    """
    server: ServerSettings
    database: DatabaseSettings
    redis: RedisSettings
    prometheus: PrometheusSettings
    containers: ContainersSettings
    logging: LoggerSettings
    security: SecuritySettings
    i18n: I18nSettings