#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from domain.entities import (
    RoleEntity,
    RolesPageEntity,
    RolesGetPageEntity,
    RoleCreateEntity,
    RoleUpdateEntity
)
from application.dtos import (
    RoleDto,
    RolesPageDto,
    RolesGetPageDto,
    RoleCreateDto,
    RoleUpdateDto
)


class AbstractRolesServiceMapper(ABC):
    """
    Converts the roles between entities and DTOs. Implemented by :class:`RolesServiceMapper`.
    """

    @abstractmethod
    def entity_to_dto(
        self,
        entity: RoleEntity
    ) -> RoleDto:
        """
        Converts :class:`RoleEntity` to :class:`RoleDto`.

        Parameters:
        - entity: :class:`RoleEntity`.

        Returns:
        - RoleDto: :class:`RoleDto` with the same data.
        """
        ...

    @abstractmethod
    def entities_to_dtos(
        self,
        entities: List[RoleEntity]
    ) -> List[RoleDto]:
        """
        Converts every :class:`RoleEntity` to :class:`RoleDto`.

        Parameters:
        - entities: :class:`RoleEntity` objects.

        Returns:
        - List: :class:`RoleDto` objects.
        """
        ...

    @abstractmethod
    def page_entity_to_dto(
        self,
        entity: RolesPageEntity
    ) -> RolesPageDto:
        """
        Converts :class:`RolesPageEntity` to :class:`RolesPageDto`.

        Parameters:
        - entity: :class:`RolesPageEntity`.

        Returns:
        - RolesPageDto: :class:`RolesPageDto` with the same data.
        """
        ...

    @abstractmethod
    def get_page_dto_to_entity(
        self,
        dto: RolesGetPageDto
    ) -> RolesGetPageEntity:
        """
        Converts :class:`RolesGetPageDto` to :class:`RolesGetPageEntity`.

        Parameters:
        - dto: :class:`RolesGetPageDto` with the page, search and sorting.

        Returns:
        - RolesGetPageEntity: :class:`RolesGetPageEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        ...

    @abstractmethod
    def create_dto_to_entity(
        self,
        dto: RoleCreateDto
    ) -> RoleCreateEntity:
        """
        Converts :class:`RoleCreateDto` to :class:`RoleCreateEntity`.

        Parameters:
        - dto: :class:`RoleCreateDto` with the values of the new role.

        Returns:
        - RoleCreateEntity: :class:`RoleCreateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        ...

    @abstractmethod
    def update_dto_to_entity(
        self,
        role_id: int,
        dto: RoleUpdateDto
    ) -> RoleUpdateEntity:
        """
        Converts :class:`RoleUpdateDto` to :class:`RoleUpdateEntity`.

        Parameters:
        - role_id: ID of the role.
        - dto: :class:`RoleUpdateDto` with the changed values.

        Returns:
        - RoleUpdateEntity: :class:`RoleUpdateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        ...
