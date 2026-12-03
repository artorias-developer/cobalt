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
    servers: List[ServerDto]
    total: int
    page: int
    pages: int

class ServerStatusDto(BaseDto):
    running: bool
    port: Optional[int] = None

class ServersGetPageDto(BaseDto):
    page: int
    search: Optional[str] = None
    sort_field: ServerSortFieldEnum = ServerSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: int = 10

class ServerCreateDto(BaseDto):
    name: str
    game_id: int
    loader_id: int
    version: str

class ServerUpdateDto(BaseDto):
    name: Optional[str] = None
    version: Optional[str] = None
    state: Optional[ServerStateEnum] = None

class ServerUpgradeDto(BaseDto):
    version: str

class ServerExecuteDto(BaseDto):
    command: str
