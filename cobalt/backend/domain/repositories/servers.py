#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional

from domain.enums import ServerStateEnum
from domain.value_objects import Batch
from domain.entities import (
    ServerEntity,
    ServersPageEntity,
    ServersGetPageEntity,
    ServerCreateEntity,
    ServerUpdateEntity
)


class AbstractServersRepository(ABC):
    """
    Storage of the servers. The services depend on it and not on a database. Implemented by :class:`ServersRepository`.
    """

    @abstractmethod
    async def get_page(
        self,
        entity: ServersGetPageEntity,
        session: Optional[Any] = None
    ) -> ServersPageEntity:
        """
        Gets one page of servers.

        Parameters:
        - entity: :class:`ServersGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServersPageEntity: :class:`ServersPageEntity` with the rows and the total count.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        server_id: int,
        session: Optional[Any] = None
    ) -> Optional[ServerEntity]:
        """
        Gets a server by the ID.

        Parameters:
        - server_id: ID of the server.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def get_many_by_ids(
        self,
        server_ids: Batch[int],
        session: Optional[Any] = None
    ) -> List[ServerEntity]:
        """
        Gets multiple existing servers by IDs.

        Parameters:
        - server_ids: IDs of the servers.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`ServerEntity` objects.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        entity: ServerCreateEntity,
        session: Optional[Any] = None
    ) -> ServerEntity:
        """
        Creates a server.

        Parameters:
        - entity: :class:`ServerCreateEntity` with the values of the new server.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` that was created.

        Raises:
        - ConflictError: If the name is taken by another server.
        - NotFoundError: If the game or the loader does not exist.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        entity: ServerUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[ServerEntity]:
        """
        Changes a server.

        Parameters:
        - entity: :class:`ServerUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If the name is taken by another server.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def get_many_by_state(
        self,
        state: ServerStateEnum,
        session: Optional[Any] = None
    ) -> List[ServerEntity]:
        """
        Gets every existing server in the state.

        Parameters:
        - state: Server state.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`ServerEntity` objects.
        """
        ...

    @abstractmethod
    async def get_states(
        self,
        session: Optional[Any] = None
    ) -> Dict[int, ServerStateEnum]:
        """
        Gets the states of all servers without the rest of their data.

        Parameters:
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - Dict: State by the ID of the server.
        """
        ...

    @abstractmethod
    async def update_many_states(
        self,
        from_states: List[ServerStateEnum],
        to_state: ServerStateEnum,
        updated_before: Optional[datetime] = None,
        server_ids: Optional[Batch[int]] = None,
        session: Optional[Any] = None
    ) -> List[int]:
        """
        Moves every server in one of the states to another state with one statement.

        Parameters:
        - from_states: States of the servers to update.
        - to_state: New state.
        - updated_before: Only servers last updated before this moment (all when None).
        - server_ids: Only these servers (all when None).
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: IDs of the updated servers.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        server_id: int,
        session: Optional[Any] = None
    ) -> Optional[ServerEntity]:
        """
        Deletes a server.

        Parameters:
        - server_id: ID of the server.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` that was deleted, or None if it does not exist.
        """
        ...
