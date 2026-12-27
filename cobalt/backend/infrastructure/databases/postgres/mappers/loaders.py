#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import (
    LoaderName,
    LoaderVersion
)
from domain.entities import (
    LoaderEntity,
    LoaderCreateEntity,
    LoaderUpdateEntity
)
from infrastructure.contracts.databases.mappers import AbstractLoadersRepositoryMapper
from infrastructure.databases.postgres.models import LoaderModel


class LoadersRepositoryMapper(AbstractLoadersRepositoryMapper):
    """
    Converts the loaders between database models and entities.
    """

    def model_to_entity(
        self,
        model: LoaderModel
    ) -> LoaderEntity:
        """
        Converts :class:`LoaderModel` to :class:`LoaderEntity`.

        Parameters:
        - model: :class:`LoaderModel`.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` with the same data.
        """
        return LoaderEntity(
            id=model.id,
            game_id=model.game_id,
            name=LoaderName(model.name),
            versions=[LoaderVersion(version) for version in model.versions],
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def models_to_entities(
        self,
        models: List[LoaderModel]
    ) -> List[LoaderEntity]:
        """
        Converts every :class:`LoaderModel` to :class:`LoaderEntity`.

        Parameters:
        - models: :class:`LoaderModel` objects.

        Returns:
        - List: :class:`LoaderEntity` objects.
        """
        return [
            self.model_to_entity(model)
            for model in models
        ]

    def create_entity_to_model(
        self,
        game_id: int,
        entity: LoaderCreateEntity
    ) -> LoaderModel:
        """
        Converts :class:`LoaderCreateEntity` to :class:`LoaderModel`.

        Parameters:
        - game_id: ID of the game.
        - entity: :class:`LoaderCreateEntity` with the values of the new loader.

        Returns:
        - LoaderModel: :class:`LoaderModel` with the same data.
        """
        return LoaderModel(
            game_id=game_id,
            name=entity.name.value,
            versions=[version.value for version in entity.versions]
        )

    def update_entity_to_model(
        self,
        model: LoaderModel,
        entity: LoaderUpdateEntity
    ) -> LoaderModel:
        """
        Writes the changed values of :class:`LoaderUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: :class:`LoaderModel`.
        - entity: :class:`LoaderUpdateEntity` with the changed values.

        Returns:
        - LoaderModel: The same row with the new values.
        """
        if entity.name is not None:
            model.name = entity.name.value

        if entity.versions is not None:
            model.versions = [version.value for version in entity.versions]

        return model