#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional

from domain.enums import (
    ServerStateEnum,
    SortDirectionEnum,
    ServerSortFieldEnum
)
from application.dtos.base import BaseDto
from application.dtos.games import GameShortDto
from application.dtos.loaders import LoaderDto
from application.dtos.attributes import AttributeDto


class ServerDto(BaseDto):
    """
    Game server with its game, loader and attributes.
    """
    id: int
    name: str
    version: str
    game: GameShortDto
    loader: LoaderDto
    attributes: List[AttributeDto]
    state: ServerStateEnum
    created_at: datetime
    updated_at: datetime

class ServersPageDto(BaseDto):
    """
    One page of servers with the total count.
    """
    servers: List[ServerDto]
    total: int
    page: int
    pages: int

class ServerStatusDto(BaseDto):
    """
    State of the server container. `port` is None when players cannot connect.
    """
    running: bool
    port: Optional[int] = None

class ServersGetPageDto(BaseDto):
    """
    Page, search and sorting of a page of servers.
    """
    page: int
    search: Optional[str] = None
    sort_field: ServerSortFieldEnum = ServerSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: int = 10

class ServerCreateDto(BaseDto):
    """
    Values of a new game server.
    """
    name: str
    game_id: int
    loader_id: int
    version: str

class ServerUpdateDto(BaseDto):
    """
    Changed values of a game server. A value that is None does not change.
    """
    name: Optional[str] = None
    version: Optional[str] = None
    state: Optional[ServerStateEnum] = None

class ServerUpgradeDto(BaseDto):
    """
    Version to upgrade a server to, see :meth:`AbstractServersService.upgrade_one`.
    """
    version: str

class ServerExecuteDto(BaseDto):
    """
    Command for the game console, see :meth:`AbstractServersService.execute`.
    """
    command: str
