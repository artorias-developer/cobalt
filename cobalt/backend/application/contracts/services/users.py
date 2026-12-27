#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import List

from application.dtos import (
    UserDto,
    UserCredentialsDto,
    UsersGetPageDto,
    UsersPageDto,
    UserCreateDto,
    UserUpdateDto
)


class AbstractUsersService(ABC):
    """
    Users of the dashboard. Implemented by :class:`UsersService`.
    """

    @abstractmethod
    async def get_page(
        self,
        dto: UsersGetPageDto
    ) -> UsersPageDto:
        """
        Gets one page of users.

        Parameters:
        - dto: :class:`UsersGetPageDto` with the page, search and sorting.

        Returns:
        - UsersPageDto: :class:`UsersPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        user_id: int
    ) -> UserDto:
        """
        Gets a user by the ID.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - UserDto: :class:`UserDto` that was found.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        ...

    @abstractmethod
    async def get_one_by_login(
        self,
        login: str
    ) -> UserDto:
        """
        Gets a user by the login.

        Parameters:
        - login: User login.

        Returns:
        - UserDto: :class:`UserDto` that was found.

        Raises:
        - AuthenticationError: If the login or the password is wrong.
        """
        ...

    @abstractmethod
    async def get_credentials_by_id(
        self,
        user_id: int
    ) -> UserCredentialsDto:
        """
        Gets the password hash and salt of a user by ID. Never cached.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - UserCredentialsDto: :class:`UserCredentialsDto` that was found.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        ...

    @abstractmethod
    async def get_credentials_by_login(
        self,
        login: str
    ) -> UserCredentialsDto:
        """
        Gets the password hash and salt of a user by login. Never cached.

        Parameters:
        - login: User login.

        Returns:
        - UserCredentialsDto: :class:`UserCredentialsDto` that was found.

        Raises:
        - AuthenticationError: If the user does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        dto: UserCreateDto
    ) -> UserDto:
        """
        Creates a user.

        Parameters:
        - dto: :class:`UserCreateDto` with the values of the new user.

        Returns:
        - UserDto: :class:`UserDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        user_id: int,
        dto: UserUpdateDto,
        with_reconnect: bool = True
    ) -> UserDto:
        """
        Changes a user.

        Parameters:
        - user_id: ID of the user.
        - dto: :class:`UserUpdateDto` with the changed values.
        - with_reconnect: Reconnect the user after a password change; False if the caller does it.

        Returns:
        - UserDto: :class:`UserDto` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist, or if the user does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        user_id: int
    ) -> None:
        """
        Deletes a user.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        user_ids: List[int]
    ) -> None:
        """
        Deletes several users with one statement. IDs that do not exist are skipped.

        Parameters:
        - user_ids: IDs of the users.

        Returns:
        - None.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If none of the users exists.
        """
        ...