#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC

from application.dtos import (
    LoaderDto,
    LoaderCreateDto,
    LoaderUpdateDto
)


class AbstractLoadersService(ABC):
    """
    Loaders of the games with their versions. Implemented by :class:`LoadersService`.
    """

    @abstractmethod
    async def get_one_by_id(
        self,
        game_id: int,
        loader_id: int
    ) -> LoaderDto:
        """
        Gets a loader by the ID.

        Parameters:
        - game_id: ID of the game.
        - loader_id: ID of the loader.

        Returns:
        - LoaderDto: :class:`LoaderDto` that was found.

        Raises:
        - NotFoundError: If the game does not have this loader.
        """
        ...

    @abstractmethod
    async def get_one_by_name(
        self,
        game_id: int,
        name: str
    ) -> LoaderDto:
        """
        Gets a loader by the name.

        Parameters:
        - game_id: ID of the game.
        - name: Loader name.

        Returns:
        - LoaderDto: :class:`LoaderDto` that was found.

        Raises:
        - NotFoundError: If the game does not have this loader.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        game_id: int,
        dto: LoaderCreateDto
    ) -> LoaderDto:
        """
        Creates a loader.

        Parameters:
        - game_id: ID of the game.
        - dto: :class:`LoaderCreateDto` with the values of the new loader.

        Returns:
        - LoaderDto: :class:`LoaderDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        game_id: int,
        dto: LoaderUpdateDto
    ) -> LoaderDto:
        """
        Changes a loader.

        Parameters:
        - game_id: ID of the game.
        - dto: :class:`LoaderUpdateDto` with the changed values.

        Returns:
        - LoaderDto: :class:`LoaderDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the loader does not exist.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        game_id: int,
        loader_id: int
    ) -> None:
        """
        Deletes a loader.

        Parameters:
        - game_id: ID of the game.
        - loader_id: ID of the loader.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the loader does not exist.
        """
        ...