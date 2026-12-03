#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, Callable, Optional


class AbstractQueue(ABC):
    """
    Abstract queue.
    """

    @abstractmethod
    async def initialize(self) -> None:
        """
        Initializes the queue.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def enqueue(
        self,
        function: Callable,
        *args: Any,
        task_key: Optional[str] = None,
        **kwargs: Any
    ) -> Any:
        """
        Enqueues a task.

        Parameters:
        - function: Function to execute.
        - args: Positional arguments.
        - task_key: Optional key the task can be canceled by (QueueConstants).
        - kwargs: Keyword arguments.

        Returns:
        - Any: Task result or job ID.
        """
        ...

    @abstractmethod
    async def cancel(
        self,
        task_key: str
    ) -> None:
        """
        Cancels the task enqueued with the key.

        A waiting task is dropped; a running task is canceled and the call returns after it has
        finished its cleanup. Does nothing when there is no such task.

        Parameters:
        - task_key: Task key.

        Returns:
        - None.
        """
        ...
