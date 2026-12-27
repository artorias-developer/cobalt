#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import GameName
from domain.entities import (
    GameEntity,
    GameShortEntity,
    GameCreateEntity,
    GameUpdateEntity
)
from infrastructure.contracts.databases.mappers import (
    AbstractGamesRepositoryMapper,
    AbstractLoadersRepositoryMapper
)
from infrastructure.databases.postgres.models import GameModel


class GamesRepositoryMapper(AbstractGamesRepositoryMapper):
    """
    Converts the games between database models and entities.
    """
    loaders_mapper: AbstractLoadersRepositoryMapper

    def __init__(
        self,
        loaders_mapper: AbstractLoadersRepositoryMapper
    ):
        self.loaders_mapper = loaders_mapper

    def model_to_entity(
        self,
        model: GameModel
    ) -> GameEntity:
        """
        Converts :class:`GameModel` to :class:`GameEntity`.

        Parameters:
        - model: :class:`GameModel`.

        Returns:
        - GameEntity: :class:`GameEntity` with the same data.
        """
        return GameEntity(
            id=model.id,
            name=GameName(model.name),
            loaders=self.loaders_mapper.models_to_entities(
                models=model.loaders
            ),
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def model_to_short_entity(
        self,
        model: GameModel
    ) -> GameShortEntity:
        """
        Converts :class:`GameModel` object to :class:`GameShortEntity` object, without loaders.

        Parameters:
        - model: :class:`GameModel`.

        Returns:
        - GameShortEntity: :class:`GameShortEntity` with the same data.
        """
        return GameShortEntity(
            id=model.id,
            name=GameName(model.name),
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def models_to_entities(
        self,
        models: List[GameModel]
    ) -> List[GameEntity]:
        """
        Converts every :class:`GameModel` to :class:`GameEntity`.

        Parameters:
        - models: :class:`GameModel` objects.

        Returns:
        - List: :class:`GameEntity` objects.
        """
        return [
            self.model_to_entity(model)
            for model in models
        ]

    def create_entity_to_model(
        self,
        entity: GameCreateEntity
    ) -> GameModel:
        """
        Converts :class:`GameCreateEntity` to :class:`GameModel`.

        Parameters:
        - entity: :class:`GameCreateEntity` with the values of the new game.

        Returns:
        - GameModel: :class:`GameModel` with the same data.
        """
        return GameModel(
            name=entity.name.value
        )

    def update_entity_to_model(
        self,
        model: GameModel,
        entity: GameUpdateEntity
    ) -> GameModel:
        """
        Writes the changed values of :class:`GameUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: :class:`GameModel`.
        - entity: :class:`GameUpdateEntity` with the changed values.

        Returns:
        - GameModel: The same row with the new values.
        """
        if entity.name is not None:
            model.name = entity.name.value

        return model