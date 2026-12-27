#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Tuple

from application.managers.connections.shared import Room


class AbstractConnectionsManager(ABC):
    """
    WebSocket connections and the rooms they are in. Implemented by :class:`ConnectionsManager`.
    """
    _connections: Dict[int, Any]
    _rooms: Dict[str, Room]

    @abstractmethod
    async def register(
        self,
        connection_id: int,
        connection: Any
    ) -> None:
        """
        Adds an accepted connection.

        Parameters:
        - connection_id: Unique connection ID.
        - connection: Accepted WebSocket connection.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unregister(
        self,
        connection_id: int
    ) -> None:
        """
        Unregisters a connection and removes it from all rooms.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
    async def get_connections(self) -> Dict[int, Any]:
        """
        Gets the open connections.

        Parameters:
        - None.

        Returns:
        - Dict: Dictionary of connections.
        """
        ...

    @abstractmethod
    async def has_connections(
        self,
        room_name: str
    ) -> bool:
        """
        Checks whether a room has at least one connection.

        Cheap enough to be called on hot paths (every streamed batch or job tick).

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.

        Returns:
        - bool: True if the room has connections, False otherwise.
        """
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
    async def send_to_room(
        self,
        room_name: str,
        data: Dict
    ) -> None:
        """
        Sends data to every connection of a room.

        Parameters:
        - room_name: Name of the room, see :class:`RoomsConstants`.
        - data: Data to send.

        Returns:
        - None.
        """
        ...

    @abstractmethod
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
        ...