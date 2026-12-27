#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.dtos import (
    SettingsDto,
    SettingsUpdateDto
)
from presentation.contracts.http.mappers import AbstractSettingsRouterMapper
from presentation.http.fastapi.v1.schemas import (
    SettingsSchema,
    SettingsUpdateSchema
)


class SettingsRouterMapper(AbstractSettingsRouterMapper):
    """
    Converts the settings between DTOs and schemas of the API.
    """

    def dto_to_schema(
        self,
        dto: SettingsDto
    ) -> SettingsSchema:
        """
        Converts :class:`SettingsDto` to :class:`SettingsSchema`.

        Parameters:
        - dto: :class:`SettingsDto`.

        Returns:
        - SettingsSchema: :class:`SettingsSchema` with the same data.
        """
        return SettingsSchema(
            id=dto.id,
            user_id=dto.user_id,
            language=dto.language,
            theme=dto.theme,
            timezone=dto.timezone,
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def update_schema_to_dto(
        self,
        schema: SettingsUpdateSchema
    ) -> SettingsUpdateDto:
        """
        Converts :class:`SettingsUpdateSchema` to :class:`SettingsUpdateDto`.

        Parameters:
        - schema: :class:`SettingsUpdateSchema` with the changed values.

        Returns:
        - SettingsUpdateDto: :class:`SettingsUpdateDto` with the same data.
        """
        return SettingsUpdateDto(
            language=schema.language,
            theme=schema.theme,
            timezone=schema.timezone
        )