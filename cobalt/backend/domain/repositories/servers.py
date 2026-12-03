#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List, Any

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
    Abstract servers repository.
    """

    @abstractmethod
    async def get_page(
        self,
        entity: ServersGetPageEntity,
        session: Optional[Any] = None
    ) -> ServersPageEntity:
        """
        Gets a paginated list of servers.

        Parameters:
        - entity: ServersGetPageEntity object.
        - session: Session object.

        Returns:
        - ServersPageEntity: ServersPageEntity object.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        server_id: int,
        session: Optional[Any] = None
    ) -> Optional[ServerEntity]:
        """
        Gets an existing server by ID.

        Parameters:
        - server_id: Server ID.
        - session: Session object.

        Returns:
        - ServerEntity: ServerEntity object.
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
        - server_ids: Batch of server IDs.
        - session: Session object.

        Returns:
        - List: List of ServerEntity objects.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        entity: ServerCreateEntity,
        session: Optional[Any] = None
    ) -> ServerEntity:
        """
        Creates a new server.

        Parameters:
        - entity: ServerCreateEntity object.
        - session: Session object.

        Returns:
        - ServerEntity: ServerEntity object.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        entity: ServerUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[ServerEntity]:
        """
        Updates an existing server.

        Parameters:
        - entity: ServerUpdateEntity object.
        - session: Session object.

        Returns:
        - ServerEntity: ServerEntity object.
        """
        ...

    @abstractmethod
    async def update_many_states(
        self,
        from_states: List[ServerStateEnum],
        to_state: ServerStateEnum,
        updated_before: Optional[datetime] = None,
        session: Optional[Any] = None
    ) -> List[int]:
        """
        Moves every server in one of the states to another state with one statement.

        Parameters:
        - from_states: States of the servers to update.
        - to_state: New state.
        - updated_before: Only servers last updated before this moment (all when None).
        - session: Session object.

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
        Deletes an existing server.

        Parameters:
        - server_id: Server ID.
        - session: Session object.

        Returns:
        - ServerEntity: ServerEntity object.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        server_ids: Batch[int],
        session: Optional[Any] = None
    ) -> List[ServerEntity]:
        """
        Deletes multiple existing servers.

        Parameters:
        - server_ids: Batch of server IDs.
        - session: Session object.

        Returns:
        - List: List of ServerEntity objects.
        """
        ...