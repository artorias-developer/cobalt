#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, List, Any

from domain.value_objects import Batch
from domain.entities import (
    RoleEntity,
    RolesPageEntity,
    RolesGetPageEntity,
    RoleCreateEntity,
    RoleUpdateEntity
)


class AbstractRolesRepository(ABC):
    """
    Storage of the roles. The services depend on it and not on a database. Implemented by :class:`RolesRepository`.
    """

    @abstractmethod
    async def get_page(
        self,
        entity: RolesGetPageEntity,
        session: Optional[Any] = None
    ) -> RolesPageEntity:
        """
        Gets one page of roles.

        Parameters:
        - entity: :class:`RolesGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RolesPageEntity: :class:`RolesPageEntity` with the rows and the total count.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        role_id: int,
        session: Optional[Any] = None
    ) -> Optional[RoleEntity]:
        """
        Gets a role by the ID.

        Parameters:
        - role_id: ID of the role.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        entity: RoleCreateEntity,
        session: Optional[Any] = None
    ) -> RoleEntity:
        """
        Creates a role.

        Parameters:
        - entity: :class:`RoleCreateEntity` with the values of the new role.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` that was created.

        Raises:
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        entity: RoleUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[RoleEntity]:
        """
        Changes a role.

        Parameters:
        - entity: :class:`RoleUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        role_id: int,
        session: Optional[Any] = None
    ) -> Optional[RoleEntity]:
        """
        Deletes a role.

        Parameters:
        - role_id: ID of the role.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` that was deleted, or None if it does not exist.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        role_ids: Batch[int],
        session: Optional[Any] = None
    ) -> List[RoleEntity]:
        """
        Deletes several roles with one statement. IDs that do not exist are skipped.

        Parameters:
        - role_ids: IDs of the roles.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`RoleEntity` objects.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...