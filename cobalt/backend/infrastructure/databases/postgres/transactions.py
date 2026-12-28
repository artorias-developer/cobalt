#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from contextvars import ContextVar, Token
from dataclasses import dataclass, field
from typing import Optional

from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from application.contracts.databases import AbstractTransactionsManager
from application.contracts.loggers import AbstractLogger


@dataclass(slots=True)
class _ContextTransaction:
    """
    Transaction bound to a single execution context.
    """
    session: AsyncSession
    token: Optional[Token] = field(default=None)


class TransactionsManager(AbstractTransactionsManager):
    """
    Transactions manager for Postgres repositories.

    A single instance is shared across the application, so the active transaction is stored in a ContextVar: every task
    (request) and every `async with` block gets its own session, and concurrent requests do not overwrite each other's
    sessions.
    """
    session_factory: async_sessionmaker
    logger: AbstractLogger

    _current: ContextVar[Optional[_ContextTransaction]]

    def __init__(
        self,
        session_factory: async_sessionmaker,
        logger: AbstractLogger
    ):
        """
        Initializes the transaction manager.

        Parameters:
        - session_factory: Factory of the database sessions.
        - logger: Logger of the application.

        Returns:
        - None.
        """
        super().__init__(logger)

        self.session_factory = session_factory
        self.logger = logger

        self._current = ContextVar(
            f"postgres_transaction_{id(self)}",
            default=None
        )

    @property
    def session(self) -> AsyncSession:
        """
        Returns the session of the transaction active in the current context.

        Parameters:
        - None.

        Returns:
        - AsyncSession: Session of the current transaction.

        Raises:
        - RuntimeError: If there is no active transaction in the current context.
        """
        transaction = self._current.get()

        if transaction is None:
            raise RuntimeError("No active transaction in the current context")

        return transaction.session

    async def __aenter__(self) -> "TransactionsManager":
        """
        Starts a new database transaction in the current context.

        Parameters:
        - None.

        Returns:
        - TransactionsManager: Manager bound to the new transaction.
        """
        transaction = _ContextTransaction(
            session=self.session_factory()
        )
        transaction.token = self._current.set(transaction)

        return self

    async def __aexit__(
        self,
        exc_type,
        exc_val,
        exc_tb
    ) -> None:
        """
        Commits or rolls back the transaction of the current context.

        Parameters:
        - exc_type: Exception type.
        - exc_val: Exception value.
        - exc_tb: Exception traceback.

        Returns:
        - None.
        """
        transaction = self._current.get()

        if transaction is None or transaction.token is None:
            return

        try:
            if exc_type is not None:
                await transaction.session.rollback()
            else:
                await transaction.session.commit()

        except Exception:
            self.logger.exception("Transaction finalization failed:")

            raise

        finally:
            try:
                await transaction.session.close()
            finally:
                self._current.reset(transaction.token)
