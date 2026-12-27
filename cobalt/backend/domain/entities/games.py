#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass

from domain.enums import (
    SortDirectionEnum,
    GameSortFieldEnum
)
from domain.value_objects import (
    GameName,
    PageNumber,
    PageLimit,
    Search
)
from domain.entities.loaders import LoaderEntity


@dataclass(slots=True)
class GameEntity:
    """
    Game.
    """
    id: int
    name: GameName
    loaders: List[LoaderEntity]
    created_at: datetime
    updated_at: datetime

@dataclass(slots=True)
class GameShortEntity:
    """
    Game without its loaders. A server embeds it, because loading every loader for it would be useless.
    """
    id: int
    name: GameName
    created_at: datetime
    updated_at: datetime

@dataclass(slots=True)
class GamesPageEntity:
    """
    One page of games with the total count.
    """
    games: List[GameEntity]
    total: int
    page: int
    pages: int

@dataclass(slots=True)
class GamesGetPageEntity:
    """
    Page, search and sorting of a page of games.
    """
    page: PageNumber
    search: Optional[Search] = None
    sort_field: GameSortFieldEnum = GameSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: PageLimit = PageLimit(10)

@dataclass(slots=True)
class GameCreateEntity:
    """
    Values of a new game.
    """
    name: GameName

@dataclass(slots=True)
class GameUpdateEntity:
    """
    Changed values of a game. A value that is None does not change.
    """
    id: int
    name: GameName