#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import CancelledError, Event, sleep, wait_for

import pytest

from infrastructure.queues import AsyncioQueue


@pytest.fixture
async def queue(logger):
    queue = AsyncioQueue(logger=logger, max_workers=1)
    await queue.initialize()

    yield queue

    for worker in queue._workers:
        worker.cancel()


async def _wait_until(condition) -> None:
    for _ in range(200):
        if condition():
            return

        await sleep(0.01)

    raise AssertionError("Condition was not met")


class TestEnqueue:
    async def test_runs_task_with_arguments(self, queue):
        done = Event()
        received = {}

        async def task(value, *, other):
            received.update(value=value, other=other)
            done.set()

        await queue.enqueue(task, 1, task_key="servers:1", other=2)
        await wait_for(done.wait(), timeout=2)

        assert received == {"value": 1, "other": 2}

    async def test_failing_task_is_logged_and_worker_continues(self, queue, logger):
        done = Event()

        async def failing():
            raise RuntimeError("boom")

        async def next_task():
            done.set()

        await queue.enqueue(failing)
        await queue.enqueue(next_task)
        await wait_for(done.wait(), timeout=2)

        logger.exception.assert_called_once()


class TestCancel:
    async def test_running_task_is_canceled_after_its_cleanup(self, queue):
        started = Event()
        steps = []

        async def install():
            try:
                started.set()
                await Event().wait()
            except CancelledError:
                steps.append("canceled")
                raise
            finally:
                await sleep(0)
                steps.append("cleanup")

        await queue.enqueue(install, task_key="servers:1")
        await wait_for(started.wait(), timeout=2)

        await queue.cancel(task_key="servers:1")

        assert steps == ["canceled", "cleanup"]
        assert queue._running == {}

    async def test_waiting_task_is_dropped(self, queue):
        release = Event()
        ran = []

        async def blocker():
            await release.wait()

        async def install():
            ran.append("install")

        async def marker():
            ran.append("marker")

        await queue.enqueue(blocker)
        await queue.enqueue(install, task_key="servers:1")
        await queue.enqueue(marker)

        await queue.cancel(task_key="servers:1")
        release.set()
        await _wait_until(lambda: ran)

        assert ran == ["marker"]
        assert queue._waiting == {}

    async def test_worker_survives_canceled_task(self, queue):
        started = Event()
        done = Event()

        async def install():
            started.set()
            await Event().wait()

        async def next_task():
            done.set()

        await queue.enqueue(install, task_key="servers:1")
        await wait_for(started.wait(), timeout=2)
        await queue.cancel(task_key="servers:1")

        await queue.enqueue(next_task)
        await wait_for(done.wait(), timeout=2)

    async def test_unknown_key_does_nothing(self, queue):
        await queue.cancel(task_key="servers:404")


class TestClose:
    async def test_waits_for_cleanup_of_running_task_and_drops_waiting(self, queue):
        started = Event()
        finished = []

        async def running():
            try:
                started.set()
                await Event().wait()
            finally:
                await sleep(0.05)
                finished.append("cleanup")

        async def waiting():
            finished.append("waiting")

        await queue.enqueue(running)
        await queue.enqueue(waiting)
        await wait_for(started.wait(), timeout=2)

        await wait_for(queue.close(), timeout=2)
        await sleep(0.05)

        assert finished == ["cleanup"]

    async def test_unused_queue_can_be_closed(self, logger):
        await AsyncioQueue(logger=logger).close()
