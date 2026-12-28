#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from hashlib import sha256
from secrets import token_urlsafe
from typing import Optional, Tuple, Union

from domain.exceptions import (
    ConflictError,
    NotFoundError,
    AuthenticationError,
    ValidationError
)
from domain.value_objects import Password, Login
from application.contracts.clients import AbstractCacheClient
from application.contracts.services import (
    AbstractUsersService,
    AbstractAuthService
)
from application.contracts.managers import AbstractConnectionsManager
from application.contracts.hashers import AbstractHasher
from application.clients.caches.shared import CacheConstants
from application.dtos import (
    UserDto,
    UserUpdateDto,
    AuthLoginDto,
    AuthSessionDto,
    AuthUpdateCredentialsDto
)


class AuthService(AbstractAuthService):
    """
    Sign-in and sessions. A session is a key in Redis with the user ID and the version of the user's sessions, see
    :class:`AbstractAuthService`.
    """
    cache_client: AbstractCacheClient
    users_service: AbstractUsersService
    hasher: AbstractHasher
    connections_manager: AbstractConnectionsManager

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        users_service: AbstractUsersService,
        hasher: AbstractHasher,
        connections_manager: AbstractConnectionsManager
    ):
        self.cache_client = cache_client
        self.users_service = users_service
        self.hasher = hasher
        self.connections_manager = connections_manager

    def _get_session_key(
        self,
        session_id: str
    ) -> str:
        """
        Builds the cache key of a session.

        The key holds a hash of the session ID: keys get into logs and database dumps, and the ID itself is enough to
        act as the user.

        Parameters:
        - session_id: ID from the session cookie.

        Returns:
        - str: Cache key.
        """
        return self.cache_client.format_key(
            template=CacheConstants.SESSION_KEY,
            session_hash=sha256(session_id.encode()).hexdigest()
        )

    @staticmethod
    def _parse_session_value(
        value: Optional[Union[str, bytes]]
    ) -> Tuple[Optional[int], Optional[str]]:
        """
        Splits a stored session value into the user ID and the sessions version.

        Parameters:
        - value: Value of the session key.

        Returns:
        - Tuple: User ID and sessions version, both None if the value is missing or in an old format.
        """
        if not value:
            return None, None

        # Redis returns raw bytes; str(bytes) would give "b'...'" and break the parsing below.
        if isinstance(value, bytes):
            value = value.decode()

        user_id, separator, sessions_version = str(value).partition(
            CacheConstants.SESSION_VALUE_SEPARATOR
        )

        if not separator or not user_id.isdigit():
            return None, None

        return int(user_id), sessions_version

    async def login(
        self,
        dto: AuthLoginDto,
        old_session_id: Optional[str] = None
    ) -> AuthSessionDto:
        """
        Checks the login and the password and creates a session. The errors for an unknown login and a wrong password
        and the time they take are the same, so logins cannot be guessed.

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
        login = Login(dto.login)
        password = Password(dto.password)

        try:
            credentials = await self.users_service.get_credentials_by_login(
                login=login.value
            )
        except AuthenticationError:
            # As slow as the check of a password, so the response time does not tell whether the login exists.
            await self.hasher.hash(
                plain=password.value,
                salt=self.hasher.generate_salt()
            )

            raise

        if not await self.hasher.verify(
            plain=password.value,
            hashed=credentials.hashed_password,
            salt=credentials.salt
        ):
            raise AuthenticationError("Invalid login or password")

        # The new session replaces the old one, a forgotten session must not stay valid.
        if old_session_id:
            old_key = self._get_session_key(
                session_id=old_session_id
            )

            await self.cache_client.delete(
                keys=old_key
            )

        session_id = token_urlsafe(32)

        key = self._get_session_key(
            session_id=session_id
        )

        # An error is shown here: without the session in Redis the cookie would be useless.
        await self.cache_client.set(
            key=key,
            value=CacheConstants.SESSION_VALUE.format(
                user_id=credentials.id,
                sessions_version=credentials.sessions_version
            ),
            expire=CacheConstants.EXPIRATION_1_DAY,
            raise_on_error=True
        )

        return AuthSessionDto(
            session_id=session_id
        )

    async def logout(
        self,
        session_id: str
    ) -> None:
        """
        Deletes user session and makes the user's WebSocket connections reconnect, so the ones opened with this session
        are closed.

        Parameters:
        - session_id: Session id.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the session could not be deleted and is still valid.
        """
        key = self._get_session_key(
            session_id=session_id
        )

        user_id, _ = self._parse_session_value(
            value=await self.cache_client.get(
                key=key,
                raise_on_error=True
            )
        )

        await self.cache_client.delete(
            keys=key,
            raise_on_error=True
        )

        if user_id is not None:
            await self.connections_manager.reconnect_user(
                user_id=user_id
            )

    async def update_credentials(
        self,
        user_id: int,
        dto: AuthUpdateCredentialsDto,
        session_id: Optional[str] = None
    ) -> None:
        """
        Updates user login and/or password. A new password ends every other session of the user; the given current
        session is written again with the new sessions version, so it stays valid.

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
        credentials = await self.users_service.get_credentials_by_id(
            user_id=user_id
        )

        if dto.new_password:
            if not dto.old_password:
                raise ValidationError("Current password is required")

            old_password = Password(dto.old_password)

            is_valid = await self.hasher.verify(
                plain=old_password.value,
                hashed=credentials.hashed_password,
                salt=credentials.salt
            )

            if not is_valid:
                raise ConflictError("Invalid current password")

        user_update_dto = UserUpdateDto(
            login=dto.login,
            password=dto.new_password
        )

        updated_user = await self.users_service.update_one(
            user_id=user_id,
            dto=user_update_dto,
            with_reconnect=False
        )

        # The new password has ended every session of the user, the current one is written again.
        if dto.new_password and session_id:
            await self.cache_client.set(
                key=self._get_session_key(
                    session_id=session_id
                ),
                value=CacheConstants.SESSION_VALUE.format(
                    user_id=user_id,
                    sessions_version=updated_user.sessions_version
                ),
                expire=CacheConstants.EXPIRATION_1_DAY,
                raise_on_error=True
            )

        # Only now: a connection that reconnects before the session is written again would be rejected.
        if dto.new_password:
            await self.connections_manager.reconnect_user(
                user_id=user_id
            )

    async def get_session_user(
        self,
        session_id: str
    ) -> Optional[UserDto]:
        """
        Gets the user of a session.

        The session is valid only while it carries the user's current sessions version; a session from before a password
        change (or in an old format) is deleted.

        Parameters:
        - session_id: ID from the session cookie.

        Returns:
        - UserDto: :class:`UserDto` object, or None if the session is missing or no longer valid.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        key = self._get_session_key(
            session_id=session_id
        )

        # Every request prolongs the session.
        cached = await self.cache_client.get(
            key=key,
            expire=CacheConstants.EXPIRATION_1_DAY,
            raise_on_error=True
        )

        if not cached:
            return None

        user_id, sessions_version = self._parse_session_value(
            value=cached
        )

        received_user = None

        if user_id is not None:
            try:
                received_user = await self.users_service.get_one_by_id(
                    user_id=user_id
                )
            except NotFoundError:
                # The user was deleted: the session is no longer valid.
                pass

        if received_user is None or received_user.sessions_version != sessions_version:
            await self.cache_client.delete(
                keys=key
            )

            return None

        return received_user
