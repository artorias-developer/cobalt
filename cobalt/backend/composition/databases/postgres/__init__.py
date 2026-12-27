#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from application.contracts.loggers import AbstractLogger
from infrastructure.configs import ApplicationConfig
from composition.dataclasses import (
    DatabaseContainer,
    MappersContainer
)

from .repositories import create_postgres_repositories
from .transactions import create_postgres_transactions_manager

__all__ = [
    "create_postgres_database_container"
]


def create_postgres_database_container(
    config: ApplicationConfig,
    mappers: MappersContainer,
    logger: AbstractLogger
) -> DatabaseContainer:
    """
    Creates the Postgres database container. It is called once while the application is built, see
    :class:`ApplicationContainer`.

    Parameters:
    - config: :class:`ApplicationConfig` of the application.
    - mappers: Mappers of the application.
    - logger: Logger of the application.

    Returns:
    - DatabaseContainer: :class:`DatabaseContainer` that is ready to use.
    """
    engine = create_async_engine(
        url=config.database.url,
        pool_size=config.database.pool_size,
        pool_recycle=config.database.pool_recycle,
        pool_timeout=config.database.pool_timeout,
        pool_pre_ping=config.database.pool_pre_ping,
        echo=False
    )

    session_factory = async_sessionmaker(
        bind=engine,
        expire_on_commit=config.database.expire_on_commit,
        class_=AsyncSession,
        autobegin=True
    )

    created_repositories = create_postgres_repositories(
        session_factory=session_factory,
        mappers=mappers.repositories,
        logger=logger
    )

    created_transactions_manager = create_postgres_transactions_manager(
        session_factory=session_factory,
        logger=logger
    )

    return DatabaseContainer(
        repositories=created_repositories,
        transactions_manager=created_transactions_manager
    )