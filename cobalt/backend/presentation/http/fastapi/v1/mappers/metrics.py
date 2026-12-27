#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from application.dtos import (
    MetricDto,
    MetricDiskDto
)
from presentation.contracts.http.mappers import AbstractMetricsRouterMapper
from presentation.http.fastapi.v1.schemas import (
    MetricSchema,
    MetricDiskSchema
)


class MetricsRouterMapper(AbstractMetricsRouterMapper):
    """
    Converts the metrics between DTOs and schemas of the API.
    """

    def dto_to_schema(
        self,
        dto: MetricDto
    ) -> MetricSchema:
        """
        Converts :class:`MetricDto` to :class:`MetricSchema`.

        Parameters:
        - dto: :class:`MetricDto`.

        Returns:
        - MetricSchema: :class:`MetricSchema` with the same data.
        """
        return MetricSchema(
            value=dto.value,
            date=dto.date
        )

    def disk_dto_to_schema(
        self,
        dto: MetricDiskDto
    ) -> MetricDiskSchema:
        """
        Converts :class:`MetricDiskDto` to :class:`MetricDiskSchema`.

        Parameters:
        - dto: :class:`MetricDiskDto`.

        Returns:
        - MetricDiskSchema: :class:`MetricDiskSchema` with the same data.
        """
        return MetricDiskSchema(
            free=dto.free,
            total=dto.total,
            last_check=dto.last_check,
            next_check=dto.next_check
        )

    def dtos_to_schemas(
        self,
        dtos: List[MetricDto]
    ) -> List[MetricSchema]:
        """
        Converts every :class:`MetricDto` to :class:`MetricSchema`.

        Parameters:
        - dtos: :class:`MetricDto` objects.

        Returns:
        - List: :class:`MetricSchema` objects.
        """
        return [
            self.dto_to_schema(dto)
            for dto in dtos
        ]