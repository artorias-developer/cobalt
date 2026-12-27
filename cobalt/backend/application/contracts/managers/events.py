#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, Dict, List

from application.contracts.interceptors import AbstractInterceptor


class AbstractEventsManager(ABC):
    """
    Handlers of the WebSocket events. Implemented by :class:`EventsManager`.
    """
    _interceptors: List[AbstractInterceptor]
    _event_handlers: Dict[str, Dict[str, Any]]

    def __init__(self):
        self._event_handlers = {}
        self._interceptors = []

    def add_interceptor(
        self,
        interceptor: AbstractInterceptor
    ) -> None:
        """
        Adds the interceptor to the events manager.

        Parameters:
        - interceptor: :class:`AbstractInterceptor`.

        Returns:
        - None.
        """
        self._interceptors.append(interceptor)

    @abstractmethod
    async def handler(self, *args: Any, **kwargs: Any) -> Any:
        """
        Reads the messages of a connection until it is closed.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    def on_event(self, *args: Any, **kwargs: Any) -> Any:
        """
        Decorator that registers a function as the handler of an event.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def dispatch_event(self, *args: Any, **kwargs: Any) -> Any:
        """
        Calls registered event handler.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - None.
        """
        ...