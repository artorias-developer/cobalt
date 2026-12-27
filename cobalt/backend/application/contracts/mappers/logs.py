#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from application.clients.containers.shared import ContainerLog
from application.dtos import LogDto


class AbstractLogsServiceMapper(ABC):
    """
    Converts the logs between entities and DTOs. Implemented by :class:`LogsServiceMapper`.
    """

    @abstractmethod
    def dataclass_to_dto(
        self,
        dataclass: ContainerLog
    ) -> LogDto:
        """
        Converts :class:`ContainerLog` to :class:`LogDto`.

        Parameters:
        - dataclass: :class:`ContainerLog`.

        Returns:
        - LogDto: :class:`LogDto` with the same data.
        """
        ...

    @abstractmethod
    def dataclasses_to_dtos(
        self,
        dataclasses: List[ContainerLog]
    ) -> List[LogDto]:
        """
        Converts every :class:`ContainerLog` to :class:`LogDto`.

        Parameters:
        - dataclasses: :class:`ContainerLog` objects.

        Returns:
        - List: :class:`LogDto` objects.
        """
        ...