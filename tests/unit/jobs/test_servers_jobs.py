#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime, timedelta, timezone

from infrastructure.schedulers.apscheduler.jobs import (
    FailedServersCheckerJob,
    StartupServersCheckerJob
)


class TestFailedServersChecker:
    async def test_fails_servers_stuck_longer_than_timeout(self, servers_service_mock, logger):
        job = FailedServersCheckerJob(servers_service=servers_service_mock, logger=logger)
        before = datetime.now(timezone.utc)

        await job.execute()

        updated_before = servers_service_mock.fail_stuck.await_args.kwargs["updated_before"]
        assert before - timedelta(hours=3) <= updated_before <= datetime.now(timezone.utc) - timedelta(hours=3)
        servers_service_mock.get_page.assert_not_awaited()


class TestStartupServersChecker:
    async def test_fails_every_stuck_server(self, servers_service_mock, logger):
        job = StartupServersCheckerJob(servers_service=servers_service_mock, logger=logger)

        await job.execute()

        servers_service_mock.fail_stuck.assert_awaited_once_with()
        servers_service_mock.resume_deletions.assert_awaited_once_with()
        servers_service_mock.get_page.assert_not_awaited()
