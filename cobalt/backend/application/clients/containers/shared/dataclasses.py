#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class ContainerLog:
    """
    One line of a container log. The timestamp is the position in the stream: after an interruption the logs are read
    again from it.
    """
    message: str
    timestamp_nanoseconds: Optional[int] = None

@dataclass(slots=True)
class ContainerStatus:
    """
    State of a container: whether it runs and the port it publishes on the host, None without one.
    """
    running: bool
    port: int