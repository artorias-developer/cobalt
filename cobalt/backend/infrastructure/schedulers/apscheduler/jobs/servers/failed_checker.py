#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later
from datetime import datetime, timezone, timedelta
from typing import ClassVar

from application.contracts.services import AbstractServersService
from application.contracts.loggers import AbstractLogger
from infrastructure.schedulers.apscheduler.jobs import BaseApschedulerJob


class FailedServersCheckerJob(BaseApschedulerJob):
    """
    Finds servers whose installation or upgrade takes too long, see :meth:`AbstractServersService.fail_stuck`.
    """
    _STUCK_TIMEOUT: ClassVar[timedelta] = timedelta(hours=3)

    servers_service: AbstractServersService

    def __init__(
        self,
        servers_service: AbstractServersService,
        logger: AbstractLogger
    ):
        super().__init__(logger)

        self.servers_service = servers_service

    async def execute(self) -> None:
        """
        Marks servers that have been installing or upgrading for longer than the timeout as INSTALL_FAILED (or
        UPGRADE_FAILED).

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.servers_service.fail_stuck(
            updated_before=datetime.now(timezone.utc) - self._STUCK_TIMEOUT
        )
