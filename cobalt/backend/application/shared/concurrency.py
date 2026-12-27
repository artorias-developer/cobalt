#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import gather, iscoroutine
from typing import Any, Awaitable, Iterable, List


async def gather_in_batches(
    awaitables: Iterable[Awaitable],
    batch_size: int = 5,
    return_exceptions: bool = False
) -> List[Any]:
    """
    Runs awaitables concurrently in batches: the next batch starts when the previous one is finished.

    Parameters:
    - awaitables: Awaitables to run.
    - batch_size: Maximum number of awaitables running at once.
    - return_exceptions: Return exceptions as results instead of raising the first one.

    Returns:
    - List: Results in the order of the awaitables.
    """
    pending = list(awaitables)
    results = []

    try:
        while pending:
            batch, pending = pending[:batch_size], pending[batch_size:]

            results.extend(
                await gather(
                    *batch,
                    return_exceptions=return_exceptions
                )
            )
    finally:
        # A failed or cancelled batch leaves coroutines that will never be awaited.
        for awaitable in pending:
            if iscoroutine(awaitable):
                awaitable.close()

    return results
