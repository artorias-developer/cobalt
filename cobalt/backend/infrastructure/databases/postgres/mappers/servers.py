#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import (
    ServerName,
    LoaderVersion
)
from domain.entities import (
    ServerEntity,
    ServerCreateEntity,
    ServerUpdateEntity
)
from domain.enums import ServerStateEnum
from infrastructure.contracts.databases.mappers import (
    AbstractServersRepositoryMapper,
    AbstractAttributesRepositoryMapper,
    AbstractGamesRepositoryMapper,
    AbstractLoadersRepositoryMapper
)
from infrastructure.databases.postgres.models import ServerModel


class ServersRepositoryMapper(AbstractServersRepositoryMapper):
    """
    Converts the servers between database models and entities.
    """
    attributes_mapper: AbstractAttributesRepositoryMapper
    games_mapper: AbstractGamesRepositoryMapper
    loaders_mapper: AbstractLoadersRepositoryMapper

    def __init__(
        self,
        attributes_mapper: AbstractAttributesRepositoryMapper,
        games_mapper: AbstractGamesRepositoryMapper,
        loaders_mapper: AbstractLoadersRepositoryMapper
    ):
        self.attributes_mapper = attributes_mapper
        self.games_mapper = games_mapper
        self.loaders_mapper = loaders_mapper

    def model_to_entity(
        self,
        model: ServerModel
    ) -> ServerEntity:
        """
        Converts :class:`ServerModel` to :class:`ServerEntity`.

        Parameters:
        - model: :class:`ServerModel`.

        Returns:
        - ServerEntity: :class:`ServerEntity` with the same data.
        """
        return ServerEntity(
            id=model.id,
            name=ServerName(model.name),
            version=LoaderVersion(model.version),
            game=self.games_mapper.model_to_short_entity(
                model=model.game
            ),
            loader=self.loaders_mapper.model_to_entity(
                model=model.loader
            ),
            attributes=self.attributes_mapper.models_to_entities(
                models=model.attributes
            ),
            state=model.state,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def models_to_entities(
        self,
        models: List[ServerModel]
    ) -> List[ServerEntity]:
        """
        Converts every :class:`ServerModel` to :class:`ServerEntity`.

        Parameters:
        - models: :class:`ServerModel` objects.

        Returns:
        - List: :class:`ServerEntity` objects.
        """
        return [
            self.model_to_entity(model)
            for model in models
        ]

    def create_entity_to_model(
        self,
        entity: ServerCreateEntity
    ) -> ServerModel:
        """
        Converts :class:`ServerCreateEntity` to :class:`ServerModel`.

        Parameters:
        - entity: :class:`ServerCreateEntity` with the values of the new server.

        Returns:
        - ServerModel: :class:`ServerModel` with the same data.
        """
        return ServerModel(
            name=entity.name.value,
            game_id=entity.game_id,
            loader_id=entity.loader_id,
            version=entity.version.value,
            state=ServerStateEnum.PENDING
        )

    def update_entity_to_model(
        self,
        model: ServerModel,
        entity: ServerUpdateEntity
    ) -> ServerModel:
        """
        Writes the changed values of :class:`ServerUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: :class:`ServerModel`.
        - entity: :class:`ServerUpdateEntity` with the changed values.

        Returns:
        - ServerModel: The same row with the new values.
        """
        if entity.name is not None:
            model.name = entity.name.value

        if entity.version is not None:
            model.version = entity.version.value

        if entity.state is not None:
            model.state = entity.state

        return model