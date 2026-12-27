#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict

from domain.enums import (
    SortDirectionEnum,
    GameSortFieldEnum
)
from presentation.http.fastapi.v1.schemas.loaders import LoaderSchema


class GameSchema(BaseModel):
    """
    Game in a response.
    """
    id: int = Field(
        ...,
        title="Game id",
        description="Game ID"
    )

    name: str = Field(
        ...,
        title="Game name",
        description="Game name"
    )

    loaders: List[LoaderSchema] = Field(
        ...,
        title="Loaders",
        description="List of available loaders for this game"
    )

    created_at: datetime = Field(
        ...,
        title="Created at",
        description="Creation timestamp"
    )

    updated_at: datetime = Field(
        ...,
        title="Updated at",
        description="Last update timestamp"
    )

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "minecraft",
                "loaders": [
                    {
                        "id": 1,
                        "game_id": 1,
                        "name": "fabric",
                        "versions": ["1.20.1", "1.19.4", "1.18.2"],
                        "created_at": "2024-01-01T12:00:00",
                        "updated_at": "2024-01-02T12:00:00"
                    }
                ],
                "created_at": "2024-01-01T12:00:00",
                "updated_at": "2024-01-02T12:00:00"
            }
        }
    )

class GameShortSchema(BaseModel):
    """
    Game without its loaders in a response.
    """
    id: int = Field(
        ...,
        title="Game id",
        description="Game ID"
    )

    name: str = Field(
        ...,
        title="Game name",
        description="Game name"
    )

    created_at: datetime = Field(
        ...,
        title="Created at",
        description="Creation timestamp"
    )

    updated_at: datetime = Field(
        ...,
        title="Updated at",
        description="Last update timestamp"
    )

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "minecraft",
                "created_at": "2024-01-01T12:00:00",
                "updated_at": "2024-01-02T12:00:00"
            }
        }
    )

class GamesPageSchema(BaseModel):
    """
    One page of games with the total count in a response.
    """
    games: List[GameSchema] = Field(
        ...,
        title="Games",
        description="List of games"
    )

    total: int = Field(
        ...,
        title="Total",
        description="Total number of games"
    )

    page: int = Field(
        ...,
        title="Page",
        description="Current page"
    )

    pages: int = Field(
        ...,
        description="Total number of pages",
        title="Pages"
    )

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "example": {
                "games": [
                    {
                        "id": 1,
                        "name": "minecraft",
                        "loaders": [
                            {
                                "id": 1,
                                "game_id": 1,
                                "name": "fabric",
                                "versions": ["1.20.1", "1.19.4", "1.18.2"],
                                "created_at": "2024-01-01T12:00:00",
                                "updated_at": "2024-01-02T12:00:00"
                            }
                        ],
                        "created_at": "2024-01-01T12:00:00",
                        "updated_at": "2024-01-02T12:00:00"
                    }
                ],
                "total": 50,
                "page": 1,
                "pages": 5
            }
        }
    )

class GamesGetPageSchema(BaseModel):
    """
    Query of a page of games with the page, search and sorting.
    """
    page: int = Field(
        1,
        title="Page",
        description="Page number"
    )

    search: Optional[str] = Field(
        None,
        title="Search",
        description="Search query"
    )

    sort_field: GameSortFieldEnum = Field(
        GameSortFieldEnum.ID,
        title="Sort field",
        description="Field to sort by"
    )

    sort_direction: SortDirectionEnum = Field(
        SortDirectionEnum.DESC,
        title="Sort direction",
        description="Sort direction"
    )

    limit: int = Field(
        10,
        title="Limit",
        description="Number of items per page"
    )

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "example": {
                "page": 1,
                "search": "Minecraft",
                "sort_field": "id",
                "sort_direction": "desc",
                "limit": 10
            }
        }
    )