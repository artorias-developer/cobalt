#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod


class AbstractJob(ABC):
    """
    Task that runs on a schedule.
    """

    @abstractmethod
    async def run(self) -> None:
        """
        Runs the job once right now, without waiting for its time.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def execute(self) -> None:
        """
        Does the work of the job.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...