#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC

from application.dtos import (
    GameDto,
    GamesGetPageDto,
    GamesPageDto,
    GameCreateDto,
    GameUpdateDto
)


class AbstractGamesService(ABC):
    """
    Games the dashboard can install. Implemented by :class:`GamesService`.
    """

    @abstractmethod
    async def get_page(
        self,
        dto: GamesGetPageDto
    ) -> GamesPageDto:
        """
        Gets one page of games.

        Parameters:
        - dto: :class:`GamesGetPageDto` with the page, search and sorting.

        Returns:
        - GamesPageDto: :class:`GamesPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If no game is found.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        game_id: int
    ) -> GameDto:
        """
        Gets a game by the ID.

        Parameters:
        - game_id: ID of the game.

        Returns:
        - GameDto: :class:`GameDto` that was found.

        Raises:
        - NotFoundError: If the game does not exist.
        """
        ...

    @abstractmethod
    async def get_one_by_name(
        self,
        name: str
    ) -> GameDto:
        """
        Gets a game by the name.

        Parameters:
        - name: Game name.

        Returns:
        - GameDto: :class:`GameDto` that was found.

        Raises:
        - NotFoundError: If the game does not exist or its module is not enabled.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        dto: GameCreateDto
    ) -> GameDto:
        """
        Adds a game.

        Parameters:
        - dto: :class:`GameCreateDto` with the values of the new game.

        Returns:
        - GameDto: :class:`GameDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        game_id: int,
        dto: GameUpdateDto
    ) -> GameDto:
        """
        Changes a game.

        Parameters:
        - game_id: ID of the game.
        - dto: :class:`GameUpdateDto` with the changed values.

        Returns:
        - GameDto: :class:`GameDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the game does not exist.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        game_id: int
    ) -> None:
        """
        Deletes a game.

        Parameters:
        - game_id: ID of the game.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the game does not exist.
        """
        ...