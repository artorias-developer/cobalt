#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import sleep

import pytest

from application.shared import gather_in_batches


class TestGatherInBatches:
    async def test_batches_limit_concurrency_and_keep_order(self):
        running = 0
        most_running = 0

        async def work(number):
            nonlocal running, most_running
            running += 1
            most_running = max(most_running, running)
            await sleep(0.01 if number % 2 else 0)
            running -= 1
            return number

        results = await gather_in_batches([work(number) for number in range(7)], batch_size=3)

        assert results == list(range(7))
        assert most_running == 3

    async def test_exceptions_are_returned_as_results(self):
        error = RuntimeError("failed")

        async def fail():
            raise error

        async def work():
            return 1

        assert await gather_in_batches([fail(), work()], batch_size=1, return_exceptions=True) == [error, 1]

    async def test_failed_batch_stops_the_next_ones(self):
        started = []

        async def fail():
            raise RuntimeError("failed")

        async def work():
            started.append(1)

        waiting = work()

        with pytest.raises(RuntimeError):
            await gather_in_batches([fail(), waiting], batch_size=1)

        assert started == []
        assert waiting.cr_frame is None
