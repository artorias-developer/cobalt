#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import CancelledError, Task, Event, Lock, create_task, sleep, current_task
from contextlib import aclosing
from time import time_ns
from typing import ClassVar, List, Dict, Optional, Tuple, cast

from domain.enums import EnvironmentEnum
from domain.exceptions import NotFoundError, UnexpectedError
from application.contracts.services import (
    AbstractLogsService,
    AbstractServersService
)
from application.contracts.games import AbstractGameModule
from application.contracts.loggers import AbstractLogger
from application.contracts.mappers import AbstractLogsServiceMapper
from application.contracts.clients import AbstractContainersClient
from application.contracts.managers import AbstractConnectionsManager
from application.clients.containers.shared import ContainerConstants
from application.managers.connections.shared import RoomsConstants
from application.managers.events.shared import LogEventEnum
from application.dtos import (
    LogDto,
    LogsSubscribeServerDto,
    LogsUnsubscribeServerDto
)


class LogsService(AbstractLogsService):
    """
    Logs from the containers, see :class:`AbstractLogsService`.
    """
    _FLUSH_INTERVAL_SECONDS: ClassVar[float] = 0.3
    _RECONNECT_DELAY_SECONDS: ClassVar[float] = 1
    _BATCH_SIZE: ClassVar[int] = 100

    _HOST_CONTAINER: str
    _streaming_tasks: Dict[str, Task]
    _cursors: Dict[str, Tuple[int, int]]

    logs_mapper: AbstractLogsServiceMapper
    containers_client: AbstractContainersClient
    connections_manager: AbstractConnectionsManager
    servers_service: AbstractServersService
    game_modules: Dict[str, AbstractGameModule]
    logger: AbstractLogger

    def __init__(
        self,
        logs_mapper: AbstractLogsServiceMapper,
        containers_client: AbstractContainersClient,
        connections_manager: AbstractConnectionsManager,
        servers_service: AbstractServersService,
        game_modules: Dict[str, AbstractGameModule],
        app_environment: EnvironmentEnum,
        logger: AbstractLogger
    ):
        self.logs_mapper = logs_mapper
        self.containers_client = containers_client
        self.connections_manager = connections_manager
        self.servers_service = servers_service
        self.game_modules = game_modules
        self.logger = logger

        self._streaming_tasks = {}
        self._cursors = {}
        self._HOST_CONTAINER = f"{app_environment}_cobalt_backend"

    def _advance_cursor(
        self,
        room_name: str,
        timestamps_nanoseconds: List[Optional[int]]
    ) -> None:
        """
        Moves room cursor forward after a batch was sent.

        The cursor is a pair of the latest sent timestamp and the number of sent lines with exactly this timestamp. The
        count is needed to skip duplicates, because Docker's since filter is inclusive.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.
        - timestamps_nanoseconds: Docker timestamps (nanoseconds) of sent logs, in order.

        Returns:
        - None.
        """
        cursor = self._cursors.get(room_name)

        for timestamp_nanoseconds in timestamps_nanoseconds:
            if timestamp_nanoseconds is None:
                continue

            if cursor and timestamp_nanoseconds < cursor[0]:
                continue

            # Lines can share a timestamp: with their number a reconnect skips exactly the ones already sent.
            if cursor and timestamp_nanoseconds == cursor[0]:
                cursor = (timestamp_nanoseconds, cursor[1] + 1)
            else:
                cursor = (timestamp_nanoseconds, 1)

        if cursor:
            self._cursors[room_name] = cursor

    async def _flush(
        self,
        room_name: str,
        batch: List,
        event: str,
        server_id: Optional[int] = None
    ) -> None:
        """
        Sends batch to room and advances room cursor.

        Must be called while holding the batch lock. A batch for a room without subscribers is dropped.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.
        - batch: List of (log data, timestamp in nanoseconds) tuples.
        - event: Name of the event.
        - server_id: Server ID (only for server logs).

        Returns:
        - None.
        """
        if not batch:
            return

        items = batch.copy()
        batch.clear()

        has_subscribers = await self.connections_manager.has_connections(
            room_name=room_name
        )

        if not has_subscribers:
            return

        data: Dict = {
            "type": "message",
            "event": event,
            "data": [log_data for log_data, _ in items]
        }

        if server_id is not None:
            data["server_id"] = server_id

        await self.connections_manager.send_to_room(
            room_name=room_name,
            data=data
        )

        self._advance_cursor(
            room_name,
            [timestamp_nanoseconds for _, timestamp_nanoseconds in items]
        )

    def _is_streaming(
        self,
        room_name: str
    ) -> bool:
        """
        Checks if a live stream is registered for a room and has not finished.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.

        Returns:
        - bool: True if the room has a running stream, False otherwise.
        """
        task = self._streaming_tasks.get(room_name)

        return task is not None and not task.done()

    def _release_room(
        self,
        room_name: str,
        stream_task: Task
    ) -> None:
        """
        Removes the stream of a room from the registry, together with its cursor.

        Runs synchronously right after the check that found the room empty, so a subscriber that joins afterwards never
        sees a stream that is about to stop and starts a new one instead.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.
        - stream_task: Stream task that is being stopped.

        Returns:
        - None.
        """
        # A newer stream has already taken over the room, its cursor must stay.
        if self._streaming_tasks.get(room_name) is not stream_task:
            return

        self._streaming_tasks.pop(room_name, None)
        self._cursors.pop(room_name, None)

    async def _periodic_flush(
        self,
        room_name: str,
        batch: List,
        batch_lock: Lock,
        stream_task: Task,
        stop_requested: Event,
        event: str,
        server_id: Optional[int] = None
    ) -> None:
        """
        Periodically flushes batch to room and stops the stream once the room is empty.

        The stream waits for the next log line, which never comes for a silent server, so the flusher is the one that
        notices the last unsubscribe and cancels the stream.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.
        - batch: Batch list.
        - batch_lock: Batch lock.
        - stream_task: Stream task to cancel when the room is empty.
        - stop_requested: Event set before the flusher cancels the stream.
        - event: Name of the event.
        - server_id: Server ID (optional, only for server logs).

        Returns:
        - None.
        """
        while True:
            await sleep(self._FLUSH_INTERVAL_SECONDS)

            has_subscribers = await self.connections_manager.has_connections(
                room_name=room_name
            )

            if not has_subscribers:
                self._release_room(room_name, stream_task)
                stop_requested.set()
                stream_task.cancel()
                return

            async with batch_lock:
                await self._flush(room_name, batch, event, server_id)

    async def _stream_logs_to_room(
        self,
        room_name: str,
        container_name: str,
        event: str,
        server_id: Optional[int] = None,
        timestamps: bool = False
    ) -> None:
        """
        Background task for streaming logs to a room.

        After a container restart the stream is reconnected from the room cursor, so logs printed while the stream was
        down are not lost. The stream ends when the room has no subscribers left.

        Parameters:
        - room_name: Room name to stream logs to.
        - container_name: Container name to stream logs from.
        - event: Name of the event.
        - server_id: Server ID (optional, only for server logs).
        - timestamps: Whether to include containers timestamps in logs.

        Returns:
        - None.
        """
        # The method always runs as a task, so there is a current one.
        stream_task = cast(Task, current_task())
        batch = []
        batch_lock = Lock()
        stop_requested = Event()

        self._cursors.setdefault(room_name, (time_ns(), 0))

        flusher_task = create_task(
            self._periodic_flush(
                room_name=room_name,
                batch=batch,
                batch_lock=batch_lock,
                stream_task=stream_task,
                stop_requested=stop_requested,
                event=event,
                server_id=server_id
            )
        )

        try:
            while await self.connections_manager.has_connections(room_name=room_name):
                since_nanoseconds, lines_to_skip = self._cursors[room_name]

                try:
                    logs = self.containers_client.container_stream_logs(
                        container_name=container_name,
                        timestamps=timestamps,
                        since_nanoseconds=since_nanoseconds
                    )

                    async with aclosing(logs):
                        async for log in logs:
                            # Docker returns the lines with the timestamp of the cursor once more.
                            if lines_to_skip > 0 and log.timestamp_nanoseconds == since_nanoseconds:
                                lines_to_skip -= 1
                                continue

                            log_dto = self.logs_mapper.dataclass_to_dto(
                                dataclass=log
                            )

                            async with batch_lock:
                                batch.append(
                                    (log_dto.model_dump(mode="json"), log.timestamp_nanoseconds)
                                )

                                if len(batch) >= self._BATCH_SIZE:
                                    await self._flush(room_name, batch, event, server_id)
                except (NotFoundError, UnexpectedError):
                    # The container is stopped or is being replaced: the stream is opened again after the delay.
                    pass
                except Exception:
                    self.logger.exception(f'Error while streaming logs to room "{room_name}":')

                async with batch_lock:
                    await self._flush(room_name, batch, event, server_id)

                await sleep(self._RECONNECT_DELAY_SECONDS)
        except CancelledError:
            # Canceled from outside, for example on shutdown, and not because the room is empty.
            if not stop_requested.is_set():
                raise

            stream_task.uncancel()
        finally:
            flusher_task.cancel()
            self._release_room(room_name, stream_task)

    def _requires_container_timestamps(
        self,
        game_name: str
    ) -> bool:
        """
        Checks if the game requires container log timestamps.

        Parameters:
        - game_name: Game name.

        Returns:
        - bool: True if container timestamps are required, False otherwise.

        Raises:
        - NotFoundError: If the module of the game is not enabled.
        """
        game_module = self.game_modules.get(game_name)

        if not game_module:
            raise NotFoundError('Game "{name}" not found', name=game_name)

        return not game_module.has_logs_timestamp

    async def host_all(self) -> List[LogDto]:
        """
        Gets the latest log lines of the dashboard.

        Parameters:
        - None.

        Returns:
        - List: :class:`LogDto` objects, from old to new.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist, or if the dashboard has not written any logs.
        """
        logs = await self.containers_client.container_logs(
            container_name=self._HOST_CONTAINER
        )

        if not logs:
            raise NotFoundError("Logs for host not found")

        return self.logs_mapper.dataclasses_to_dtos(
            dataclasses=logs
        )

    async def server_all(
        self,
        server_id: int
    ) -> List[LogDto]:
        """
        Gets the latest console lines of a server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - List: :class:`LogDto` objects, from old to new.

        Raises:
        - NotFoundError: If the server does not exist, if the container does not exist, or if the server has not written
          any logs.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        server = await self.servers_service.get_one_by_id(
            server_id=server_id
        )

        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        with_timestamps = self._requires_container_timestamps(
            game_name=server.game.name
        )

        logs = await self.containers_client.container_logs(
            container_name=container_name,
            timestamps=with_timestamps
        )

        if not logs:
            raise NotFoundError("Logs for server with ID {server_id} not found", server_id=server_id)

        return self.logs_mapper.dataclasses_to_dtos(
            dataclasses=logs
        )

    async def subscribe_host(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the new log lines of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        room_name = RoomsConstants.HOST_LOGS_KEY

        await self.connections_manager.join_room(
            connection_id=connection_id,
            room_name=room_name,
            metadata={
                "type": "logs",
                "target": "host",
                "container_name": self._HOST_CONTAINER
            }
        )

        if self._is_streaming(room_name):
            return

        self._streaming_tasks[room_name] = create_task(
            self._stream_logs_to_room(
                room_name=room_name,
                container_name=self._HOST_CONTAINER,
                event=LogEventEnum.HOST_LOG
            )
        )

    async def subscribe_server(
        self,
        connection_id: int,
        dto: LogsSubscribeServerDto
    ) -> None:
        """
        Starts sending the new log lines of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`LogsSubscribeServerDto`.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        room_name = RoomsConstants.SERVER_LOGS_KEY.format(
            server_id=dto.server_id
        )

        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=dto.server_id
        )

        # Before the room is joined: a connection must not wait in the room of a server that does not exist.
        server = await self.servers_service.get_one_by_id(
            server_id=dto.server_id
        )

        with_timestamps = self._requires_container_timestamps(
            game_name=server.game.name
        )

        await self.connections_manager.join_room(
            connection_id=connection_id,
            room_name=room_name,
            metadata={
                "type": "logs",
                "target": "server",
                "server_id": dto.server_id,
                "container_name": container_name
            }
        )

        if self._is_streaming(room_name):
            return

        self._streaming_tasks[room_name] = create_task(
            self._stream_logs_to_room(
                room_name=room_name,
                container_name=container_name,
                event=LogEventEnum.SERVER_LOG,
                server_id=dto.server_id,
                timestamps=with_timestamps
            )
        )

    async def unsubscribe_host(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the new log lines of the host to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=RoomsConstants.HOST_LOGS_KEY
        )

    async def unsubscribe_server(
        self,
        connection_id: int,
        dto: LogsUnsubscribeServerDto
    ) -> None:
        """
        Stops sending the new log lines of a server to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`LogsUnsubscribeServerDto`.

        Returns:
        - None.
        """
        room_name = RoomsConstants.SERVER_LOGS_KEY.format(
            server_id=dto.server_id
        )

        await self.connections_manager.leave_room(
            connection_id=connection_id,
            room_name=room_name
        )
