#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from datetime import datetime
from typing import Dict, List, Optional

from domain.enums import ServerStateEnum
from application.dtos import (
    ServerDto,
    ServersGetPageDto,
    ServersPageDto,
    ServerCreateDto,
    ServerUpdateDto,
    ServerUpgradeDto,
    ServerExecuteDto,
    ServerStatusDto
)


class AbstractServersService(ABC):
    """
    Game servers. Long operations only start here and go on in an :class:`AbstractQueue`, their progress comes as live
    states. Implemented by :class:`ServersService`.
    """

    @abstractmethod
    async def get_page(
        self,
        dto: ServersGetPageDto
    ) -> ServersPageDto:
        """
        Gets one page of servers.

        Parameters:
        - dto: :class:`ServersGetPageDto` with the page, search and sorting.

        Returns:
        - ServersPageDto: :class:`ServersPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        server_id: int
    ) -> ServerDto:
        """
        Gets a server by the ID.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - ServerDto: :class:`ServerDto` that was found.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        dto: ServerCreateDto
    ) -> ServerDto:
        """
        Creates a server and puts its installation into the queue.

        Parameters:
        - dto: :class:`ServerCreateDto` with the values of the new server.

        Returns:
        - ServerDto: :class:`ServerDto` that was created.

        Raises:
        - NotFoundError: If the game does not have this loader, if the loader does not have this version, or if the game
          or the loader does not exist or is not enabled.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
        """
        ...

    @abstractmethod
    async def upgrade_one(
        self,
        server_id: int,
        dto: ServerUpgradeDto
    ) -> None:
        """
        Starts the upgrade of a server to a newer version. It goes on in the queue.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`ServerUpgradeDto`.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, if the game or the loader does not exist or is not enabled, or if
          the loader does not have this version.
        - ConflictError: If the server is still being installed, if the server is already being upgraded, if the server
          is being deleted, if the game does not support upgrades, if the server already has this version, or if the
          version is not newer than the installed one.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        server_id: int,
        dto: ServerUpdateDto
    ) -> ServerDto:
        """
        Changes a server.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`ServerUpdateDto` with the changed values.

        Returns:
        - ServerDto: :class:`ServerDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server does not exist.
        """
        ...

    @abstractmethod
    async def fail_stuck(
        self,
        updated_before: Optional[datetime] = None
    ) -> List[int]:
        """
        Stops the tasks of the servers stuck in installation or upgrade and marks the servers as failed.

        Parameters:
        - updated_before: Only servers last updated before this moment (all when None).

        Returns:
        - List: IDs of the servers marked as failed.
        """
        ...

    @abstractmethod
    async def get_states(self) -> Dict[int, ServerStateEnum]:
        """
        Gets the states of all servers, always from the database.

        Parameters:
        - None.

        Returns:
        - Dict: State by the ID of the server.
        """
        ...

    @abstractmethod
    async def resume_deletions(self) -> None:
        """
        Continues the deletions interrupted by a restart.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        server_id: int
    ) -> None:
        """
        Puts the deletion of a server with the containers and files into the queue.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the state of a server has changed
          in the meantime.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        server_ids: List[int]
    ) -> None:
        """
        Puts the deletion of several servers with the containers and files into the queue.

        Parameters:
        - server_ids: IDs of the servers.

        Returns:
        - None.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If a server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If a server is being installed, upgraded or deleted, or if the state of a server has changed in
          the meantime.
        """
        ...

    @abstractmethod
    async def cancel_one(
        self,
        server_id: int
    ) -> None:
        """
        Cancels the installation or the upgrade that is running for a server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If no installation or upgrade is running.
        """
        ...

    @abstractmethod
    async def start(
        self,
        server_id: int
    ) -> None:
        """
        Starts the container of a server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        ...

    @abstractmethod
    async def stop(
        self,
        server_id: int
    ) -> None:
        """
        Stops the container of a server and waits until the game has saved the world.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        ...

    @abstractmethod
    async def restart(
        self,
        server_id: int
    ) -> None:
        """
        Stops the container of a server and starts it again.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        ...

    @abstractmethod
    async def execute(
        self,
        server_id: int,
        dto: ServerExecuteDto
    ) -> None:
        """
        Sends a command to the console of the game. Its answer comes with the logs.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`ServerExecuteDto`.

        Returns:
        - None.

        Raises:
        - ValidationError: If the command has control characters such as a line break, or if a value is not valid.
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, if the server is not installed, or if
          the server is not running.
        """
        ...

    @abstractmethod
    async def status(
        self,
        server_id: int
    ) -> ServerStatusDto:
        """
        Gets whether the container of a server runs and the port of the server.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - ServerStatusDto: :class:`ServerStatusDto`.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        """
        ...

    @abstractmethod
    async def subscribe_states(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the state changes of all servers to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def unsubscribe_states(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the state changes of the servers to a connection.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        ...
