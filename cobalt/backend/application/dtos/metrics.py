#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime

from application.dtos.base import BaseDto


class MetricDto(BaseDto):
    """
    CPU or memory usage in percent at one moment.
    """
    value: float
    date: datetime

class MetricDiskDto(BaseDto):
    """
    Disk space of the host in bytes with the time of the last and the next check.
    """
    free: int
    total: int
    last_check: datetime
    next_check: datetime

class MetricsSubscribeServerDto(BaseDto):
    """
    Server whose metrics a connection wants to receive.
    """
    server_id: int

class MetricsUnsubscribeServerDto(BaseDto):
    """
    Server whose metrics a connection does not want to receive any more.
    """
    server_id: int
