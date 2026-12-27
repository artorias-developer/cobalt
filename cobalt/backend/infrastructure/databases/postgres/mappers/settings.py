#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from domain.entities import SettingsEntity, SettingsUpdateEntity
from infrastructure.contracts.databases.mappers import AbstractSettingsRepositoryMapper
from infrastructure.databases.postgres.models import SettingsModel


class SettingsRepositoryMapper(AbstractSettingsRepositoryMapper):
    """
    Converts the settings between database models and entities.
    """

    def model_to_entity(
        self,
        model: SettingsModel
    ) -> SettingsEntity:
        """
        Converts :class:`SettingsModel` to :class:`SettingsEntity`.

        Parameters:
        - model: :class:`SettingsModel`.

        Returns:
        - SettingsEntity: :class:`SettingsEntity` with the same data.
        """
        return SettingsEntity(
            id=model.id,
            user_id=model.user_id,
            language=model.language,
            theme=model.theme,
            timezone=model.timezone,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def update_entity_to_model(
        self,
        model: SettingsModel,
        entity: SettingsUpdateEntity
    ) -> SettingsModel:
        """
        Writes the changed values of :class:`SettingsUpdateEntity` into the row. A value that is None is skipped.

        Parameters:
        - model: :class:`SettingsModel`.
        - entity: :class:`SettingsUpdateEntity` with the changed values.

        Returns:
        - SettingsModel: The same row with the new values.
        """
        if entity.language is not None:
            model.language = entity.language

        if entity.theme is not None:
            model.theme = entity.theme

        if entity.timezone is not None:
            model.timezone = entity.timezone

        return model