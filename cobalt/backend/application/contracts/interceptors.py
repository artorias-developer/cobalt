#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, Callable


class AbstractInterceptor(ABC):
    """
    Code around every WebSocket event, like a middleware around a request. Implemented by :class:`WsErrorsInterceptor`.
    """

    @abstractmethod
    async def dispatch(
        self,
        call_next: Callable,
        *args: Any,
        **kwargs: Any
    ) -> None:
        """
        Runs code around the next handler.

        Parameters:
        - call_next: Async callable that processes the next handler in chain.
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...
