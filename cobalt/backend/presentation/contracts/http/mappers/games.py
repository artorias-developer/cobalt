#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from application.dtos import (
    GameDto,
    GameShortDto,
    GamesGetPageDto,
    GamesPageDto
)


class AbstractGamesRouterMapper(ABC):
    """
    Converts the games between DTOs and schemas of the API. Implemented by :class:`GamesRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: GameDto
    ) -> Any:
        """
        Converts :class:`GameDto` to a schema of the response.

        Parameters:
        - dto: :class:`GameDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[GameDto]
    ) -> List[Any]:
        """
        Converts several :class:`GameDto` to schemas of the response.

        Parameters:
        - dtos: :class:`GameDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...

    @abstractmethod
    def dto_to_short_schema(
        self,
        dto: GameShortDto
    ) -> Any:
        """
        Converts :class:`GameShortDto` object to short schema object.

        Parameters:
        - dto: :class:`GameShortDto`.

        Returns:
        - Any: Server schema object.
        """
        ...

    @abstractmethod
    def page_dto_to_schema(
        self,
        dto: GamesPageDto
    ) -> Any:
        """
        Converts :class:`GamesPageDto` to a schema of the response.

        Parameters:
        - dto: :class:`GamesPageDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def get_page_schema_to_dto(
        self,
        schema: Any
    ) -> GamesGetPageDto:
        """
        Converts a schema to :class:`GamesGetPageDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - GamesGetPageDto: :class:`GamesGetPageDto` with the same data.
        """
        ...
