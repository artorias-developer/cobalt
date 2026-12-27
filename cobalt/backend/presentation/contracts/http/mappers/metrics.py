#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from application.dtos import (
    MetricDto,
    MetricDiskDto
)


class AbstractMetricsRouterMapper(ABC):
    """
    Converts the metrics between DTOs and schemas of the API. Implemented by :class:`MetricsRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: MetricDto
    ) -> Any:
        """
        Converts :class:`MetricDto` to a schema of the response.

        Parameters:
        - dto: :class:`MetricDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def disk_dto_to_schema(
        self,
        dto: MetricDiskDto
    ) -> Any:
        """
        Converts :class:`MetricDiskDto` to a schema of the response.

        Parameters:
        - dto: :class:`MetricDiskDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[MetricDto]
    ) -> List[Any]:
        """
        Converts several :class:`MetricDto` to schemas of the response.

        Parameters:
        - dtos: :class:`MetricDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...