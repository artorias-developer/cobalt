#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass, field
from typing import Set, Dict, Any


@dataclass(slots=True)
class Room:
    """
    Connections that receive the same live data. The metadata tells what the room is about, for example the server ID.
    """
    connections: Set[int] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)