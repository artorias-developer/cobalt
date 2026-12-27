#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, List, Any

from domain.value_objects import Batch
from domain.entities import (
    UserEntity,
    UsersPageEntity,
    UsersGetPageEntity,
    UserCreateEntity,
    UserUpdateEntity
)


class AbstractUsersRepository(ABC):
    """
    Storage of the users. The services depend on it and not on a database. Implemented by :class:`UsersRepository`.
    """

    @abstractmethod
    async def get_page(
        self,
        entity: UsersGetPageEntity,
        session: Optional[Any] = None
    ) -> UsersPageEntity:
        """
        Gets one page of users.

        Parameters:
        - entity: :class:`UsersGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UsersPageEntity: :class:`UsersPageEntity` with the rows and the total count.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        user_id: int,
        session: Optional[Any] = None
    ) -> Optional[UserEntity]:
        """
        Gets a user by the ID.

        Parameters:
        - user_id: ID of the user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def get_one_by_login(
        self,
        login: str,
        session: Optional[Any] = None
    ) -> Optional[UserEntity]:
        """
        Gets a user by the login.

        Parameters:
        - login: Login of the user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        entity: UserCreateEntity,
        session: Optional[Any] = None
    ) -> UserEntity:
        """
        Creates a user.

        Parameters:
        - entity: :class:`UserCreateEntity` with the values of the new user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was created.

        Raises:
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        entity: UserUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[UserEntity]:
        """
        Changes a user.

        Parameters:
        - entity: :class:`UserUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` after the change, or None if it does not exist.

        Raises:
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        user_id: int,
        session: Optional[Any] = None
    ) -> Optional[UserEntity]:
        """
        Deletes a user.

        Parameters:
        - user_id: ID of the user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was deleted, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        user_ids: Batch[int],
        session: Optional[Any] = None
    ) -> List[UserEntity]:
        """
        Deletes several users with one statement. IDs that do not exist are skipped.

        Parameters:
        - user_ids: IDs of the users.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`UserEntity` objects.
        """
        ...