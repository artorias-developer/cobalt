#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum
from functools import lru_cache
from inspect import Parameter, signature, iscoroutine
from itertools import count
from typing import Awaitable, Callable, Any, Dict, Iterator, List, Mapping, Optional, Tuple

from fastapi import WebSocket
from fastapi.params import Depends
from orjson import JSONDecodeError, loads
from pydantic import BaseModel

from domain.exceptions import ValidationError
from application.dtos import UserDto
from application.contracts.managers import (
    AbstractEventsManager,
    AbstractConnectionsManager
)


class EventsManager(AbstractEventsManager):
    """
    WebSocket events: registers the handlers, reads the messages and runs the handlers with their dependencies.
    """
    _connection_ids: Iterator[int]

    connections_manager: AbstractConnectionsManager

    def __init__(
        self,
        connections_manager: AbstractConnectionsManager
    ):
        super().__init__()

        self.connections_manager = connections_manager
        self._connection_ids = count(start=1)

    @staticmethod
    @lru_cache(maxsize=None)
    def _get_parameters(
        function: Callable
    ) -> Mapping[str, Parameter]:
        """
        Gets the parameters of a handler or a dependency. They are inspected once and not for every message: the
        handlers are registered at startup, so the cache does not grow.

        Parameters:
        - function: Handler or dependency.

        Returns:
        - Mapping: Parameters by name.
        """
        return signature(function).parameters

    async def _call_with_context(
        self,
        function: Callable,
        context: Dict[str, Any]
    ) -> Any:
        """
        Executes a function with parameters automatically injected from context.

        Parameters:
        - function: Callable to be executed.
        - context: Dictionary with available context values.

        Returns:
        - Any: Result of the function execution.
        """
        function_kwargs = {
            name: context[name]
            for name in self._get_parameters(function)
            if name in context
        }

        result = function(**function_kwargs)

        if iscoroutine(result):
            result = await result

        return result

    async def execute_event_dependencies(
        self,
        dependencies: List[Depends],
        context: Dict[str, Any]
    ) -> None:
        """
        Runs event dependencies in order.

        Parameters:
        - dependencies: Dependencies to be executed.
        - context: Dictionary with available context values.

        Returns:
        - None.
        """
        for dependency in dependencies:
            if dependency.dependency is not None:
                await self._call_with_context(dependency.dependency, context)

    async def resolve_handler_dependencies(
        self,
        handler: Callable,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Resolves arguments in the handler.

        Parameters:
        - handler: Callable function (the event handler).
        - context: Dictionary with available context values.

        Returns:
        - Dict: Dictionary with the resolved arguments.
        """
        kwargs = {}

        for name, param in self._get_parameters(handler).items():
            if isinstance(param.default, Depends) and param.default.dependency is not None:
                kwargs[name] = await self._call_with_context(param.default.dependency, context)
                continue

            try:
                is_model = isinstance(param.annotation, type) and issubclass(param.annotation, BaseModel)
            except TypeError:
                is_model = False

            if name in context:
                value = context[name]
                if is_model and not isinstance(value, param.annotation):
                    kwargs[name] = param.annotation.model_validate(value)
                else:
                    kwargs[name] = value
                continue

            if is_model:
                kwargs[name] = param.annotation.model_validate(context.get("data", {}))

        return kwargs

    @staticmethod
    def _parse_message(
        text: Optional[str]
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Parses a message of the client.

        Parameters:
        - text: Message text, None for a binary message.

        Returns:
        - Tuple: Event name and event data.

        Raises:
        - ValidationError: If the message is not a JSON object with an event name and an object as data.
        """
        try:
            message = loads(text or "")
        except JSONDecodeError as error:
            raise ValidationError("Invalid message format") from error

        if not isinstance(message, dict):
            raise ValidationError("Invalid message format")

        event = message.get("event")
        data = message.get("data", {})

        if not isinstance(event, str) or not isinstance(data, dict):
            raise ValidationError("Invalid message format")

        return event, data

    async def _run_with_interceptors(
        self,
        function: Callable[[], Awaitable[None]],
        websocket: WebSocket
    ) -> None:
        """
        Runs a function wrapped in the interceptors, in the order of their registration.

        Parameters:
        - function: Async function to run.
        - websocket: WebSocket connection of the client.

        Returns:
        - None.
        """
        chain = function

        for interceptor in reversed(self._interceptors):
            current_interceptor = interceptor
            current_chain = chain

            # The default values keep the interceptor of this step, a closure would only see the last one.
            async def call_next_wrapper(step_interceptor=current_interceptor, next_function=current_chain) -> None:
                """
                Calls the next interceptor, or the function itself after the last one.

                Parameters:
                - step_interceptor: Interceptor of this step.
                - next_function: Function the interceptor calls next. The default value binds the one of this step.

                Returns:
                - None.
                """
                await step_interceptor.dispatch(next_function, websocket=websocket)

            chain = call_next_wrapper

        await chain()

    async def handler(
        self,
        websocket: WebSocket
    ) -> None:
        """
        Handles WebSockets events.

        Every connection gets its own ID, so a user can have several of them (tabs, devices). An invalid message is
        answered with an error and does not close the connection.

        Parameters:
        - websocket: WebSocket connection of the client.

        Returns:
        - None.
        """
        await websocket.accept()

        user = websocket.state.user
        connection_id = next(self._connection_ids)

        await self.connections_manager.register(
            connection_id=connection_id,
            connection=websocket
        )

        try:
            while (message := await websocket.receive())["type"] != "websocket.disconnect":
                async def _process(text: Optional[str] = message.get("text")) -> None:
                    """
                    Reads the messages of the connection until it is closed.

                    Parameters:
                    - text: Text of the message.

                    Returns:
                    - None.

                    Raises:
                    - ValidationError: If the message is not a JSON object with an event name and an object as data, or
                      if there is no handler for the event.
                    """
                    event, data = self._parse_message(
                        text=text
                    )

                    await self._execute_event(
                        event=event,
                        data=data,
                        websocket=websocket,
                        connection_id=connection_id,
                        user=user
                    )

                await self._run_with_interceptors(
                    function=_process,
                    websocket=websocket
                )
        finally:
            await self.connections_manager.unregister(
                connection_id=connection_id
            )

    def on_event(
        self,
        event: StrEnum,
        handler: Callable,
        dependencies: Optional[List[Depends]] = None
    ) -> None:
        """
        Decorator that registers a function as the handler of an event.

        Parameters:
        - event: Name of the event.
        - handler: Callable to be executed.
        - dependencies: Dependencies to be executed.

        Returns:
        - None.
        """
        self._event_handlers[event] = {
            "handler": handler,
            "dependencies": dependencies or []
        }

    async def _execute_event(
        self,
        event: str,
        data: Any,
        websocket: WebSocket,
        connection_id: int,
        user: UserDto
    ) -> None:
        """
        Runs the dependencies and the handler of an event.

        Parameters:
        - event: Name of the event.
        - data: Data to be processed.
        - websocket: WebSocket connection of the client.
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - user: :class:`UserDto`.

        Returns:
        - None.

        Raises:
        - ValidationError: If there is no handler for the event.
        """
        context = {
            "websocket": websocket,
            "connection_id": connection_id,
            "event": event,
            "data": data,
            "user": user
        }

        if event not in self._event_handlers:
            raise ValidationError('Unknown event "{event}"', event=event)

        event_data = self._event_handlers[event]

        await self.execute_event_dependencies(
            dependencies=event_data["dependencies"],
            context=context
        )

        handler_kwargs = await self.resolve_handler_dependencies(
            handler=event_data["handler"],
            context=context
        )

        await event_data["handler"](**handler_kwargs)
