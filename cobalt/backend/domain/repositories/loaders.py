#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, Any

from domain.entities import (
    LoaderEntity,
    LoaderCreateEntity,
    LoaderUpdateEntity
)


class AbstractLoadersRepository(ABC):
    """
    Storage of the loaders. The services depend on it and not on a database. Implemented by :class:`LoadersRepository`.
    """

    @abstractmethod
    async def get_one_by_name(
        self,
        name: str,
        game_id: int,
        session: Optional[Any] = None
    ) -> Optional[LoaderEntity]:
        """
        Gets a loader by the name.

        Parameters:
        - name: Name of the loader.
        - game_id: Game Loader ID.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        loader_id: int,
        game_id: int,
        session: Optional[Any] = None
    ) -> Optional[LoaderEntity]:
        """
        Gets a loader by the ID.

        Parameters:
        - loader_id: ID of the loader.
        - game_id: ID of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        game_id: int,
        entity: LoaderCreateEntity,
        session: Optional[Any] = None
    ) -> LoaderEntity:
        """
        Creates a loader.

        Parameters:
        - game_id: ID of the game.
        - entity: :class:`LoaderCreateEntity` with the values of the new loader.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was created.

        Raises:
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        game_id: int,
        entity: LoaderUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[LoaderEntity]:
        """
        Changes a loader.

        Parameters:
        - game_id: ID of the game.
        - entity: :class:`LoaderUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        game_id: int,
        loader_id: int,
        session: Optional[Any] = None
    ) -> Optional[LoaderEntity]:
        """
        Deletes a loader.

        Parameters:
        - game_id: ID of the game.
        - loader_id: ID of the loader.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was deleted, or None if it does not exist.
        """
        ...