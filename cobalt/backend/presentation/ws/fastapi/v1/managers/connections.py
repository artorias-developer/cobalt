#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import Lock, wait_for
from typing import ClassVar, Dict, Optional, Any, List, Tuple

from fastapi import WebSocket, WebSocketDisconnect
from orjson import dumps

from application.contracts.managers import AbstractConnectionsManager
from application.contracts.loggers import AbstractLogger
from application.managers.connections.shared import Room, ConnectionConstants
from application.shared import gather_in_batches


class ConnectionsManager(AbstractConnectionsManager):
    """
    WebSocket connections of this process and the rooms they are in.
    """
    _BATCH_SIZE: ClassVar[int] = 50
    _SEND_TIMEOUT_SECONDS: ClassVar[float] = 10
    _CLOSE_TIMEOUT_SECONDS: ClassVar[float] = 10

    _connections: Dict[int, WebSocket]
    _rooms: Dict[str, Room]
    _lock: Lock

    logger: AbstractLogger

    def __init__(
        self,
        logger: AbstractLogger
    ):
        self.logger = logger
        self._connections = {}
        self._rooms = {}
        self._lock = Lock()

    def _leave_room(
        self,
        connection_id: int,
        room_name: str
    ) -> None:
        """
        Takes a connection out of a room. The caller must hold `_lock`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - room_name: Name of the room, see :class:`RoomsConstants`.

        Returns:
        - None.
        """
        if room_name in self._rooms and connection_id in self._rooms[room_name].connections:
            self._rooms[room_name].connections.discard(connection_id)

            if len(self._rooms[room_name].connections) == 0:
                del self._rooms[room_name]

    def _unregister(
        self,
        connection_id: int
    ) -> None:
        """
        Removes a connection from all rooms. The caller must hold `_lock`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        if connection_id not in self._connections:
            return

        for room_name, room in self._rooms.copy().items():
            if connection_id in room.connections:
                self._leave_room(connection_id, room_name)

        del self._connections[connection_id]

    async def register(
        self,
        connection_id: int,
        connection: WebSocket
    ) -> None:
        """
        Registers a new WebSockets connection.

        Parameters:
        - connection_id: Unique connection identifier.
        - connection: Accepted WebSocket connection.

        Returns:
        - None.
        """
        async with self._lock:
            self._connections[connection_id] = connection

    async def unregister(
        self,
        connection_id: int
    ) -> None:
        """
        Unregisters connection and removes it from all rooms.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        async with self._lock:
            self._unregister(connection_id)

    async def _close(
        self,
        connection_id: int,
        code: int = 1000,
        reason: Optional[str] = None
    ) -> None:
        """
        Closes a connection and removes it from all rooms, even if the closing fails.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - code: WebSocket close code.
        - reason: Optional close reason.

        Returns:
        - None.
        """
        async with self._lock:
            connection = self._connections.get(connection_id)

        if not connection:
            return

        # Outside the lock: a slow client must not block the other connections.
        try:
            await wait_for(
                connection.close(code=code, reason=reason),
                timeout=self._CLOSE_TIMEOUT_SECONDS
            )
        except Exception:
            self.logger.exception(f"Error while closing connection {connection_id}:")
        finally:
            async with self._lock:
                self._unregister(connection_id)

    async def disconnect(
        self,
        connection_id: int
    ) -> None:
        """
        Closes a connection and removes it from all rooms.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self._close(connection_id)

    async def reconnect(
        self,
        connection_id: int
    ) -> None:
        """
        Closes and unregisters a connection with a close code that tells the client to reconnect immediately.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self._close(
            connection_id,
            code=ConnectionConstants.RECONNECT_CLOSE_CODE,
            reason=ConnectionConstants.RECONNECT_CLOSE_REASON
        )

    async def reconnect_user(
        self,
        user_id: int
    ) -> None:
        """
        Tells every connection of the user to reconnect, so each one is authenticated again with its session.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - None.
        """
        connections = await self.get_connections()

        await gather_in_batches(
            awaitables=[
                self.reconnect(
                    connection_id=connection_id
                )
                for connection_id, connection in connections.items()
                if connection.state.user.id == user_id
            ],
            batch_size=self._BATCH_SIZE
        )

    async def get_connections(self) -> Dict[int, WebSocket]:
        """
        Gets the open connections.

        Parameters:
        - None.

        Returns:
        - Dict: Dictionary of connections.
        """
        async with self._lock:
            return self._connections.copy()

    async def has_connections(
        self,
        room_name: str
    ) -> bool:
        """
        Checks whether a room has at least one connection.

        Reads the rooms without the lock and without copying: the check does not await, so it cannot interleave with a
        change of the rooms.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.

        Returns:
        - bool: True if the room has connections, False otherwise.
        """
        room = self._rooms.get(room_name)

        return room is not None and len(room.connections) > 0

    async def find_rooms_by_metadata(
        self,
        **filters: Any
    ) -> List[Tuple[str, Room]]:
        """
        Finds rooms by their metadata, for example all rooms with the metrics of a server.

        Parameters:
        - **filters: Key-value pairs to match against room metadata.

        Returns:
        - List: List of tuples with room name and Room object.
        """
        # Nothing is awaited here, so the rooms cannot change meanwhile. The caller gets copies, because it does await.
        return [
            (
                room_name,
                Room(
                    connections=room.connections.copy(),
                    metadata=room.metadata.copy()
                )
            )
            for room_name, room in self._rooms.items()
            if all(room.metadata.get(key) == value for key, value in filters.items())
        ]

    async def join_room(
        self,
        connection_id: int,
        room_name: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Puts a connection into a room. The room is created if it does not exist.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - room_name: Name of the room, see :class:`RoomsConstants`.
        - metadata: Metadata for the room.

        Returns:
        - None.
        """
        async with self._lock:
            # The connection was closed while its event was handled.
            if connection_id not in self._connections:
                return

            if room_name not in self._rooms:
                self._rooms[room_name] = Room(
                    connections=set(),
                    metadata=metadata or {}
                )

            self._rooms[room_name].connections.add(connection_id)

    async def leave_room(
        self,
        connection_id: int,
        room_name: str
    ) -> None:
        """
        Takes a connection out of a room. An empty room is deleted.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - room_name: Name of the room, see :class:`RoomsConstants`.

        Returns:
        - None.
        """
        async with self._lock:
            self._leave_room(connection_id, room_name)

    async def send_to_room(
        self,
        room_name: str,
        data: Dict
    ) -> None:
        """
        Sends data to all connections in a room.

        The message is serialized once with orjson and sent to the connections concurrently in batches, so a slow client
        does not delay the others of its batch. A connection that does not take the message in time is closed, so a hung
        client cannot hold up the next messages of the room.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.
        - data: Data to send.

        Returns:
        - None.
        """
        async with self._lock:
            room = self._rooms.get(room_name)
            connections = (
                {
                    connection_id: self._connections[connection_id]
                    for connection_id in room.connections
                    if connection_id in self._connections
                }
                if room else {}
            )

        if not connections:
            return

        text = dumps(data).decode()

        # Outside the lock: a slow client must not block the other connections.
        results = await gather_in_batches(
            awaitables=[
                wait_for(
                    connection.send_text(text),
                    timeout=self._SEND_TIMEOUT_SECONDS
                )
                for connection in connections.values()
            ],
            batch_size=self._BATCH_SIZE,
            return_exceptions=True
        )

        disconnected = set()
        hung = []

        for connection_id, result in zip(connections.keys(), results):
            if isinstance(result, WebSocketDisconnect):
                disconnected.add(connection_id)
            elif isinstance(result, TimeoutError):
                hung.append(connection_id)
            elif isinstance(result, Exception):
                self.logger.error(
                    f'Error while sending message to room "{room_name}": {result!r}'
                )

        if disconnected:
            async with self._lock:
                for connection_id in disconnected:
                    self._unregister(connection_id)

        await gather_in_batches(
            awaitables=[
                self.reconnect(
                    connection_id=connection_id
                )
                for connection_id in hung
            ],
            batch_size=self._BATCH_SIZE
        )

    async def send_to_connection(
        self,
        connection_id: int,
        data: Dict
    ) -> None:
        """
        Sends data to one connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - data: Data to send.

        Returns:
        - None.
        """
        async with self._lock:
            connection = self._connections.get(connection_id)

        if not connection:
            return

        try:
            await wait_for(
                connection.send_text(dumps(data).decode()),
                timeout=self._SEND_TIMEOUT_SECONDS
            )
        except WebSocketDisconnect:
            async with self._lock:
                self._unregister(connection_id)
        except TimeoutError:
            await self.reconnect(
                connection_id=connection_id
            )
        except Exception:
            self.logger.exception(f"Error while sending message to connection {connection_id}:")