#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from domain.entities import (
    SettingsEntity,
    SettingsUpdateEntity
)
from application.contracts.mappers import AbstractSettingsServiceMapper
from application.dtos import (
    SettingsDto,
    SettingsUpdateDto
)


class SettingsServiceMapper(AbstractSettingsServiceMapper):
    """
    Converts the settings between entities and DTOs.
    """

    def entity_to_dto(
        self,
        entity: SettingsEntity
    ) -> SettingsDto:
        """
        Converts :class:`SettingsEntity` to :class:`SettingsDto`.

        Parameters:
        - entity: :class:`SettingsEntity`.

        Returns:
        - SettingsDto: :class:`SettingsDto` with the same data.
        """
        return SettingsDto(
            id=entity.id,
            user_id=entity.user_id,
            language=entity.language,
            theme=entity.theme,
            timezone=entity.timezone,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    def update_dto_to_entity(
        self,
        dto: SettingsUpdateDto
    ) -> SettingsUpdateEntity:
        """
        Converts :class:`SettingsUpdateDto` to :class:`SettingsUpdateEntity`.

        Parameters:
        - dto: :class:`SettingsUpdateDto` with the changed values.

        Returns:
        - SettingsUpdateEntity: :class:`SettingsUpdateEntity` with the same data.
        """
        return SettingsUpdateEntity(
            language=dto.language,
            theme=dto.theme,
            timezone=dto.timezone
        )