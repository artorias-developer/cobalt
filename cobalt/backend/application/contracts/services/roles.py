#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import List

from application.dtos import (
    RoleDto,
    RolesGetPageDto,
    RolesPageDto,
    RoleCreateDto,
    RoleUpdateDto
)


class AbstractRolesService(ABC):
    """
    Roles and their permissions. Implemented by :class:`RolesService`.
    """

    @abstractmethod
    async def get_page(
        self,
        dto: RolesGetPageDto
    ) -> RolesPageDto:
        """
        Gets one page of roles.

        Parameters:
        - dto: :class:`RolesGetPageDto` with the page, search and sorting.

        Returns:
        - RolesPageDto: :class:`RolesPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        role_id: int
    ) -> RoleDto:
        """
        Gets a role by the ID.

        Parameters:
        - role_id: ID of the role.

        Returns:
        - RoleDto: :class:`RoleDto` that was found.

        Raises:
        - NotFoundError: If the role does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        dto: RoleCreateDto
    ) -> RoleDto:
        """
        Creates a role.

        Parameters:
        - dto: :class:`RoleCreateDto` with the values of the new role.

        Returns:
        - RoleDto: :class:`RoleDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        role_id: int,
        dto: RoleUpdateDto
    ) -> RoleDto:
        """
        Changes a role.

        Parameters:
        - role_id: ID of the role.
        - dto: :class:`RoleUpdateDto` with the changed values.

        Returns:
        - RoleDto: :class:`RoleDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the role does not exist.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        role_id: int
    ) -> None:
        """
        Deletes a role.

        Parameters:
        - role_id: ID of the role.

        Returns:
        - None.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the role does not exist.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        role_ids: List[int]
    ) -> None:
        """
        Deletes several roles with one statement. IDs that do not exist are skipped.

        Parameters:
        - role_ids: IDs of the roles.

        Returns:
        - None.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If none of the roles exists.
        """
        ...