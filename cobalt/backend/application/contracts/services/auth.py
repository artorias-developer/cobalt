#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional

from application.dtos import (
    UserDto,
    AuthLoginDto,
    AuthSessionDto,
    AuthUpdateCredentialsDto
)


class AbstractAuthService(ABC):
    """
    Sign-in, sessions and own credentials. Implemented by :class:`AuthService`.
    """

    @abstractmethod
    async def login(
        self,
        dto: AuthLoginDto,
        old_session_id: Optional[str] = None
    ) -> AuthSessionDto:
        """
        Checks the login and the password and creates a session. The errors for an unknown login and a wrong password
        are the same, so logins cannot be guessed.

        Parameters:
        - dto: :class:`AuthLoginDto`.
        - old_session_id: Old session ID.

        Returns:
        - AuthSessionDto: :class:`AuthSessionDto`.

        Raises:
        - ValidationError: If a value is not valid.
        - AuthenticationError: If the login or the password is wrong.
        - UnexpectedError: If the cache cannot be reached.
        """
        ...

    @abstractmethod
    async def logout(
        self,
        session_id: str
    ) -> None:
        """
        Ends a session.

        Parameters:
        - session_id: ID from the session cookie.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        ...

    @abstractmethod
    async def update_credentials(
        self,
        user_id: int,
        dto: AuthUpdateCredentialsDto,
        session_id: Optional[str] = None
    ) -> None:
        """
        Updates user login and/or password. A new password ends every other session of the user; the given current
        session stays valid.

        Parameters:
        - user_id: ID of the user.
        - dto: :class:`AuthUpdateCredentialsDto`.
        - session_id: Current session ID.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the user does not exist, or if the role does not exist.
        - ValidationError: If the new password comes without the current one, or if a value is not valid.
        - ConflictError: If the current password is wrong, or if the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason, or if the cache cannot be reached.
        """
        ...

    @abstractmethod
    async def get_session_user(
        self,
        session_id: str
    ) -> Optional[UserDto]:
        """
        Gets session by ID.

        Parameters:
        - session_id: ID from the session cookie.

        Returns:
        - UserDto: :class:`UserDto` that was found, or None if it does not exist.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        ...
