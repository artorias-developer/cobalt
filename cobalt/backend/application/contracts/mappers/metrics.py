#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from application.clients.metrics.shared import MetricPoint
from application.dtos import MetricDto


class AbstractMetricsServiceMapper(ABC):
    """
    Converts the metrics between entities and DTOs. Implemented by :class:`MetricsServiceMapper`.
    """

    @abstractmethod
    def dataclass_to_dto(
        self,
        dataclass: MetricPoint
    ) -> MetricDto:
        """
        Converts :class:`MetricPoint` to :class:`MetricDto`.

        Parameters:
        - dataclass: :class:`MetricPoint`.

        Returns:
        - MetricDto: :class:`MetricDto` with the same data.
        """
        ...

    @abstractmethod
    def dataclasses_to_dtos(
        self,
        dataclasses: List[MetricPoint]
    ) -> List[MetricDto]:
        """
        Converts every :class:`MetricPoint` to :class:`MetricDto`.

        Parameters:
        - dataclasses: :class:`MetricPoint` objects.

        Returns:
        - List: :class:`MetricDto` objects.
        """
        ...