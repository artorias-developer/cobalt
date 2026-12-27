#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.dtos.base import BaseDto


class LogDto(BaseDto):
    """
    One log line.
    """
    message: str

class LogsSubscribeServerDto(BaseDto):
    """
    Server whose logs a connection wants to receive.
    """
    server_id: int

class LogsUnsubscribeServerDto(BaseDto):
    """
    Server whose logs a connection does not want to receive any more.
    """
    server_id: int
