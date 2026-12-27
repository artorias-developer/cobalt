#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from application.dtos import LogDto


class AbstractLogsRouterMapper(ABC):
    """
    Converts the logs between DTOs and schemas of the API. Implemented by :class:`LogsRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: LogDto
    ) -> Any:
        """
        Converts :class:`LogDto` to a schema of the response.

        Parameters:
        - dto: :class:`LogDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[LogDto]
    ) -> List[Any]:
        """
        Converts several :class:`LogDto` to schemas of the response.

        Parameters:
        - dtos: :class:`LogDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...
