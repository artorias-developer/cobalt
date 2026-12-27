#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, Any

from domain.entities import (
    GameEntity,
    GamesPageEntity,
    GameCreateEntity,
    GameUpdateEntity,
    GamesGetPageEntity
)


class AbstractGamesRepository(ABC):
    """
    Storage of the games. The services depend on it and not on a database. Implemented by :class:`GamesRepository`.
    """

    @abstractmethod
    async def get_page(
        self,
        entity: GamesGetPageEntity,
        session: Optional[Any] = None
    ) -> GamesPageEntity:
        """
        Gets one page of games.

        Parameters:
        - entity: :class:`GamesGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GamesPageEntity: :class:`GamesPageEntity` with the rows and the total count.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        game_id: int,
        session: Optional[Any] = None
    ) -> Optional[GameEntity]:
        """
        Gets a game by the ID.

        Parameters:
        - game_id: ID of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def get_one_by_name(
        self,
        name: str,
        session: Optional[Any] = None
    ) -> Optional[GameEntity]:
        """
        Gets a game by the name.

        Parameters:
        - name: Name of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        entity: GameCreateEntity,
        session: Optional[Any] = None
    ) -> GameEntity:
        """
        Adds a game.

        Parameters:
        - entity: :class:`GameCreateEntity` with the values of the new game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was created.

        Raises:
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        entity: GameUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[GameEntity]:
        """
        Changes a game.

        Parameters:
        - entity: :class:`GameUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        game_id: int,
        session: Optional[Any] = None
    ) -> Optional[GameEntity]:
        """
        Deletes a game.

        Parameters:
        - game_id: ID of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was deleted, or None if it does not exist.
        """
        ...