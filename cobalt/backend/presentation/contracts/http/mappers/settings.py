#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any

from application.dtos import (
    SettingsDto,
    SettingsUpdateDto
)


class AbstractSettingsRouterMapper(ABC):
    """
    Converts the settings between DTOs and schemas of the API. Implemented by :class:`SettingsRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: SettingsDto
    ) -> Any:
        """
        Converts :class:`SettingsDto` to a schema of the response.

        Parameters:
        - dto: :class:`SettingsDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def update_schema_to_dto(
        self,
        schema: Any
    ) -> SettingsUpdateDto:
        """
        Converts a schema to :class:`SettingsUpdateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - SettingsUpdateDto: :class:`SettingsUpdateDto` with the same data.
        """
        ...