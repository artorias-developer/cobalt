#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import Task, Queue, Semaphore, create_task, sleep, wait
from typing import Any, Callable, Dict, Optional, Set

from application.contracts.queues import AbstractQueue
from application.contracts.loggers import AbstractLogger
from application.queues.shared import QueueItem
from application.shared import gather_in_batches


class AsyncioQueue(AbstractQueue):
    """
    Async in-process queue using asyncio.Queue with a semaphore-limited worker pool. Tasks enqueued with a key can be
    canceled while waiting or running.
    """
    _queue: Queue
    _semaphore: Semaphore
    _workers: list[Task]
    _waiting: Dict[str, QueueItem]
    _running: Dict[str, Task]
    _tasks: Set[Task]

    logger: AbstractLogger
    max_workers: int

    def __init__(
        self,
        logger: AbstractLogger,
        max_workers: int = 5
    ):
        self.logger = logger
        self.max_workers = max_workers
        self._waiting = {}
        self._running = {}
        self._tasks = set()

    async def initialize(self) -> None:
        """
        Initializes the queue, semaphore, and worker pool.

        Parameters:
        - None.

        Returns:
        - None.
        """
        self._queue = Queue()
        self._semaphore = Semaphore(self.max_workers)
        self._workers = [
            create_task(self._worker())
            for _ in range(self.max_workers)
        ]

    async def _worker(self) -> None:
        """
        Worker coroutine that continuously pulls tasks from the queue and executes them.

        Each task runs in its own asyncio task, so canceling it does not stop the worker.

        Parameters:
        - None.

        Returns:
        - None.
        """
        while True:
            item: QueueItem = await self._queue.get()

            # A newer task can have the same key, then the entry belongs to it.
            if item.task_key is not None and self._waiting.get(item.task_key) is item:
                del self._waiting[item.task_key]

            if not item.canceled:
                async with self._semaphore:
                    await self._run(item)

            self._queue.task_done()
            await sleep(0.01)

    async def _run(
        self,
        item: QueueItem
    ) -> None:
        """
        Runs a queue item as a separate task, registered under its key while it runs.

        Parameters:
        - item: :class:`QueueItem`.

        Returns:
        - None.
        """
        task = create_task(
            self._execute_with_error_handling(
                item.function,
                *item.arguments,
                **item.keyword_arguments
            )
        )

        # The event loop keeps only a weak reference to a task.
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

        if item.task_key is not None:
            self._running[item.task_key] = task

        try:
            # Unlike `await task`, this does not raise when the task is canceled, so the worker goes on.
            await wait({task})
        finally:
            if item.task_key is not None and self._running.get(item.task_key) is task:
                del self._running[item.task_key]

    async def _execute_with_error_handling(
        self,
        function: Callable,
        *args: Any,
        **kwargs: Any
    ) -> None:
        """
        Wrapper that handles errors in task execution.

        Parameters:
        - function: Function to execute.
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        try:
            await function(*args, **kwargs)
        except Exception:
            self.logger.exception(f'Error while executing task "{function.__name__}":')

    async def enqueue(
        self,
        function: Callable,
        *args: Any,
        task_key: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """
        Adds a task to the queue for asynchronous execution. Queue size is unlimited. Tasks are processed concurrently
        up to max_workers.

        Parameters:
        - function: Async function to execute.
        - *args: Positional arguments for the function.
        - task_key: Optional key the task can be canceled by.
        - **kwargs: Keyword arguments for the function.

        Returns:
        - None.
        """
        if not hasattr(self, "_queue"):
            await self.initialize()

        item = QueueItem(
            function=function,
            arguments=args,
            keyword_arguments=kwargs,
            task_key=task_key
        )

        if task_key is not None:
            self._waiting[task_key] = item

        await self._queue.put(item)

    async def cancel(
        self,
        task_key: str
    ) -> None:
        """
        Cancels the task enqueued with the key.

        A waiting task is dropped; a running task is canceled and the call returns after it has finished its cleanup
        (its `finally` blocks). Does nothing when there is no such task.

        Parameters:
        - task_key: Task key.

        Returns:
        - None.
        """
        item = self._waiting.pop(task_key, None)

        if item is not None:
            item.canceled = True

        task = self._running.get(task_key)

        if task is None or task.done():
            return

        task.cancel()
        await wait({task})

    async def close(self) -> None:
        """
        Stops the workers and cancels the running tasks. Returns after the tasks have finished their cleanup (their
        `finally` blocks); waiting tasks are dropped.

        Parameters:
        - None.

        Returns:
        - None.
        """
        if not hasattr(self, "_queue"):
            return

        # Workers first, so they do not take the next waiting task.
        for worker in self._workers:
            worker.cancel()

        await gather_in_batches(
            awaitables=self._workers,
            return_exceptions=True
        )

        tasks = set(self._tasks)

        for task in tasks:
            task.cancel()

        if tasks:
            await wait(tasks)
