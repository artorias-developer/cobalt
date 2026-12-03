#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional, Tuple


@dataclass(slots=True)
class QueueItem:
    """
    A task waiting in the queue.
    """
    function: Callable
    arguments: Tuple[Any, ...] = field(default_factory=tuple)
    keyword_arguments: Dict[str, Any] = field(default_factory=dict)
    task_key: Optional[str] = None
    canceled: bool = False
