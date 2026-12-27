#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpUsersRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the users. Implemented by :class:`HttpUsersRouter`.
    """

    @abstractmethod
    async def get_page(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets one page of users.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        ...

    @abstractmethod
    async def get_me(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets the signed-in user with the settings.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.
        """
        ...

    @abstractmethod
    async def get_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets a user by the ID.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        ...

    @abstractmethod
    async def create_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Creates a user.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Changes a user.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist, or if the user does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Deletes a user.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        ...

    @abstractmethod
    async def delete_many(self, *args: Any, **kwargs: Any) -> Any:
        """
        Deletes several users with one statement. IDs that do not exist are skipped.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If none of the users exists.
        """
        ...
