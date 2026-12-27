#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional

from application.dtos.base import BaseDto


class LoaderDto(BaseDto):
    """
    Loader of a game.
    """
    id: int
    game_id: int
    name: str
    versions: List[str]
    created_at: datetime
    updated_at: datetime

class LoaderCreateDto(BaseDto):
    """
    Values of a new loader of a game.
    """
    name: str
    versions: List[str]

class LoaderUpdateDto(BaseDto):
    """
    Changed values of a loader of a game. A value that is None does not change.
    """
    id: int
    name: Optional[str] = None
    versions: Optional[List[str]] = None
