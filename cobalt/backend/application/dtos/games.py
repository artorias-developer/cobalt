#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional

from domain.enums import (
    SortDirectionEnum,
    GameSortFieldEnum
)
from application.dtos.base import BaseDto
from application.dtos.loaders import LoaderDto


class GameDto(BaseDto):
    """
    Game.
    """
    id: int
    name: str
    loaders: List[LoaderDto]
    created_at: datetime
    updated_at: datetime

class GameShortDto(BaseDto):
    """
    Game without its loaders.
    """
    id: int
    name: str
    created_at: datetime
    updated_at: datetime

class GamesPageDto(BaseDto):
    """
    One page of games with the total count.
    """
    games: List[GameDto]
    total: int
    page: int
    pages: int

class GamesGetPageDto(BaseDto):
    """
    Page, search and sorting of a page of games.
    """
    page: int
    search: Optional[str] = None
    sort_field: GameSortFieldEnum = GameSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: int = 10

class GameCreateDto(BaseDto):
    """
    Values of a new game.
    """
    name: str

class GameUpdateDto(BaseDto):
    """
    Changed values of a game. A value that is None does not change.
    """
    name: str
