#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import Optional, List
from dataclasses import dataclass

from domain.value_objects import (
    LoaderName,
    LoaderVersion
)


@dataclass(slots=True)
class LoaderEntity:
    """
    Loader of a game.
    """
    id: int
    game_id: int
    name: LoaderName
    versions: List[LoaderVersion]
    created_at: datetime
    updated_at: datetime

@dataclass(slots=True)
class LoaderCreateEntity:
    """
    Values of a new loader of a game.
    """
    name: LoaderName
    versions: List[LoaderVersion]

@dataclass(slots=True)
class LoaderUpdateEntity:
    """
    Changed values of a loader of a game. A value that is None does not change.
    """
    id: int
    name: Optional[LoaderName] = None
    versions: Optional[List[LoaderVersion]] = None