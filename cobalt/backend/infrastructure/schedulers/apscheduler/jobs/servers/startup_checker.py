#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later
from application.contracts.services import AbstractServersService
from application.contracts.loggers import AbstractLogger
from infrastructure.schedulers.apscheduler.jobs import BaseApschedulerJob


class StartupServersCheckerJob(BaseApschedulerJob):
    """
    Cleans up after the previous run once at startup, see :meth:`AbstractServersService.fail_stuck` and
    :meth:`AbstractServersService.resume_deletions`.
    """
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
        Marks every server left installing or upgrading by the previous run as INSTALL_FAILED (or UPGRADE_FAILED) and
        continues the interrupted deletions: the in-process queue lost its tasks on restart.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.servers_service.fail_stuck()
        await self.servers_service.resume_deletions()
