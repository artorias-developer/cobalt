#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import AttributeKey
from domain.entities import (
    AttributeEntity,
    AttributeCreateEntity,
    AttributeUpdateEntity
)
from infrastructure.contracts.databases.mappers import AbstractAttributesRepositoryMapper
from infrastructure.databases.postgres.models import AttributeModel


class AttributesRepositoryMapper(AbstractAttributesRepositoryMapper):
    """
    Converts the attributes between database models and entities.
    """

    def model_to_entity(
        self,
        model: AttributeModel
    ) -> AttributeEntity:
        """
        Converts :class:`AttributeModel` to :class:`AttributeEntity`.

        Parameters:
        - model: :class:`AttributeModel`.

        Returns:
        - AttributeEntity: :class:`AttributeEntity` with the same data.
        """
        return AttributeEntity(
            id=model.id,
            server_id=model.server_id,
            key=AttributeKey(model.key),
            value=model.value,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def models_to_entities(
        self,
        models: List[AttributeModel]
    ) -> List[AttributeEntity]:
        """
        Converts every :class:`AttributeModel` to :class:`AttributeEntity`.

        Parameters:
        - models: :class:`AttributeModel` objects.

        Returns:
        - List: :class:`AttributeEntity` objects.
        """
        return [
            self.model_to_entity(model)
            for model in models
        ]

    def create_entity_to_model(
        self,
        server_id: int,
        entity: AttributeCreateEntity
    ) -> AttributeModel:
        """
        Converts :class:`AttributeCreateEntity` to :class:`AttributeModel`.

        Parameters:
        - server_id: ID of the server.
        - entity: :class:`AttributeCreateEntity` with the values of the new attribute.

        Returns:
        - AttributeModel: :class:`AttributeModel` with the same data.
        """
        return AttributeModel(
            server_id=server_id,
            key=entity.key.value,
            value=entity.value
        )

    def create_entities_to_models(
        self,
        server_id: int,
        entities: List[AttributeCreateEntity]
    ) -> List[AttributeModel]:
        """
        Converts every :class:`AttributeCreateEntity` to :class:`AttributeModel`.

        Parameters:
        - server_id: ID of the server.
        - entities: :class:`AttributeCreateEntity` objects.

        Returns:
        - List: :class:`AttributeModel` objects.
        """
        return [
            self.create_entity_to_model(server_id, entity)
            for entity in entities
        ]

    def update_entity_to_model(
        self,
        model: AttributeModel,
        entity: AttributeUpdateEntity
    ) -> AttributeModel:
        """
        Writes the changed values of :class:`AttributeUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: :class:`AttributeModel`.
        - entity: :class:`AttributeUpdateEntity` with the changed values.

        Returns:
        - AttributeModel: The same row with the new values.
        """
        if entity.key is not None:
            model.key = entity.key.value

        if entity.value is not None:
            model.value = entity.value

        return model

    def update_entities_to_models(
        self,
        models: List[AttributeModel],
        entities: List[AttributeUpdateEntity]
    ) -> List[AttributeModel]:
        """
        Writes the changed values of :class:`AttributeUpdateEntity` into the rows. A value that is None is skipped.

        Parameters:
        - models: :class:`AttributeModel` objects.
        - entities: :class:`AttributeUpdateEntity` objects.

        Returns:
        - List: :class:`AttributeModel` objects.
        """
        mapped_models = {
            model.id: model
            for model in models
        }

        updated_models = []

        for entity in entities:
            model = mapped_models.get(entity.id)

            if not model:
                continue

            model = self.update_entity_to_model(
                model=model,
                entity=entity
            )

            updated_models.append(model)

        return updated_models