#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpAuthRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the authentication. Implemented by :class:`HttpAuthRouter`.
    """

    @abstractmethod
    async def login(self, *args: Any, **kwargs: Any) -> Any:
        """
        Signs the user in and sets the session cookie.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - AuthenticationError: If the login or the password is wrong.
        - UnexpectedError: If the cache cannot be reached.
        """
        ...

    @abstractmethod
    async def logout(self, *args: Any, **kwargs: Any) -> Any:
        """
        Signs the user out and deletes the session cookie.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        ...

    @abstractmethod
    async def update_credentials(self, *args: Any, **kwargs: Any) -> Any:
        """
        Changes the login or the password of the signed-in user. The current session stays valid.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the user does not exist, or if the role does not exist.
        - ValidationError: If the new password comes without the current one, or if a value is not valid.
        - ConflictError: If the current password is wrong, or if the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason, or if the cache cannot be reached.
        """
        ...

