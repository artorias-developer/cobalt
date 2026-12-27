#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, TypeVar

from application.contracts.loggers import AbstractLogger


AbstractRepository = TypeVar("AbstractRepository")


class AbstractTransactionsManager(ABC):
    """
    Transaction around several repository calls: they are committed together or not at all. Implemented by
    :class:`TransactionsManager`.
    """
    logger: AbstractLogger

    def __init__(
        self,
        logger: AbstractLogger
    ):
        self.logger = logger

    @property
    @abstractmethod
    def session(self) -> Any:
        """
        Returns the session of the transaction active in the current context.

        The manager may be shared between concurrent tasks, so the session must be bound to the execution context, not
        to the manager instance.

        Parameters:
        - None.

        Returns:
        - Any: Session of the current transaction.

        Raises:
        - RuntimeError: If there is no active transaction in the current context.
        """
        ...

    @abstractmethod
    async def __aenter__(self) -> "AbstractTransactionsManager":
        """
        Starts the transaction.

        Parameters:
        - None.

        Returns:
        - AbstractTransaction: Current transaction instance.
        """
        ...

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Commits or rolls back the transaction.

        Parameters:
        - exc_type: Exception type.
        - exc_val: Exception value.
        - exc_tb: Exception traceback.

        Returns:
        - None.
        """
        ...
