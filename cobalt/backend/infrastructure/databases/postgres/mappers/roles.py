#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import RoleName
from domain.entities import (
    RoleEntity,
    RoleCreateEntity,
    RoleUpdateEntity
)
from infrastructure.contracts.databases.mappers import AbstractRolesRepositoryMapper
from infrastructure.databases.postgres.models import RoleModel


class RolesRepositoryMapper(AbstractRolesRepositoryMapper):
    """
    Converts the roles between database models and entities.
    """

    def model_to_entity(
        self,
        model: RoleModel
    ) -> RoleEntity:
        """
        Converts :class:`RoleModel` to :class:`RoleEntity`.

        Parameters:
        - model: :class:`RoleModel`.

        Returns:
        - RoleEntity: :class:`RoleEntity` with the same data.
        """
        return RoleEntity(
            id=model.id,
            name=RoleName(model.name),
            permissions=model.permissions,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def models_to_entities(
        self,
        models: List[RoleModel]
    ) -> List[RoleEntity]:
        """
        Converts every :class:`RoleModel` to :class:`RoleEntity`.

        Parameters:
        - models: :class:`RoleModel` objects.

        Returns:
        - List: :class:`RoleEntity` objects.
        """
        return [
            self.model_to_entity(model)
            for model in models
        ]

    def create_entity_to_model(
        self,
        entity: RoleCreateEntity
    ) -> RoleModel:
        """
        Converts :class:`RoleCreateEntity` to :class:`RoleModel`.

        Parameters:
        - entity: :class:`RoleCreateEntity` with the values of the new role.

        Returns:
        - RoleModel: :class:`RoleModel` with the same data.
        """
        return RoleModel(
            name=entity.name.value,
            permissions=entity.permissions
        )

    def update_entity_to_model(
        self,
        model: RoleModel,
        entity: RoleUpdateEntity
    ) -> RoleModel:
        """
        Writes the changed values of :class:`RoleUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: :class:`RoleModel`.
        - entity: :class:`RoleUpdateEntity` with the changed values.

        Returns:
        - RoleModel: The same row with the new values.
        """
        if entity.name is not None:
            model.name = entity.name.value

        if entity.permissions is not None:
            model.permissions = entity.permissions

        return model