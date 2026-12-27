#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod

from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.schedulers import AbstractJob


class BaseApschedulerJob(AbstractJob):
    """
    Base of the Apscheduler jobs. An error in a job is logged and does not stop the next runs.
    """
    logger: AbstractLogger

    def __init__(
        self,
        logger: AbstractLogger
    ):
        self.logger = logger

    async def run(self) -> None:
        """
        Runs the job once right now, without waiting for its time.

        Parameters:
        - None.

        Returns:
        - None.
        """
        try:
            await self.execute()
        except Exception:
            self.logger.exception(f"Manual execution of job failed:")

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