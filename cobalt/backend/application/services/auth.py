#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from secrets import token_urlsafe
from typing import Optional

from domain.exceptions import (
    ConflictError,
    AuthenticationError,
    ValidationError
)
from domain.value_objects import Password, Login
from application.contracts.clients import AbstractCacheClient
from application.contracts.services import (
    AbstractUsersService,
    AbstractAuthService
)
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
    Auth service for session-based authentication using Redis.
    """
    cache_client: AbstractCacheClient
    users_service: AbstractUsersService
    hasher: AbstractHasher

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        users_service: AbstractUsersService,
        hasher: AbstractHasher
    ):
        self.cache_client = cache_client
        self.users_service = users_service
        self.hasher = hasher

    async def login(
        self,
        dto: AuthLoginDto,
        old_session_id: Optional[str] = None
    ) -> AuthSessionDto:
        """
        Authenticates user and creates session.

        Parameters:
        - dto: AuthLoginDto object.
        - old_session_id: Old session ID.

        Returns:
        - AuthSessionDto: AuthSessionDto object.
        """
        login = Login(dto.login)
        password = Password(dto.password)

        credentials = await self.users_service.get_credentials_by_login(
            login=login.value
        )

        if not await self.hasher.verify(
            plain=password.value,
            hashed=credentials.hashed_password,
            salt=credentials.salt
        ):
            raise AuthenticationError("Invalid login or password")

        if old_session_id:
            old_key = self.cache_client.format_key(
                template=CacheConstants.SESSION_KEY,
                session_id=old_session_id
            )

            await self.cache_client.delete(
                keys=old_key
            )

        session_id = token_urlsafe(32)

        key = self.cache_client.format_key(
            template=CacheConstants.SESSION_KEY,
            session_id=session_id
        )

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
        Deletes user session.

        Parameters:
        - session_id: Session id.

        Returns:
        - None.
        """
        key = self.cache_client.format_key(
            template=CacheConstants.SESSION_KEY,
            session_id=session_id
        )

        await self.cache_client.delete(
            keys=key
        )

    async def update_credentials(
        self,
        user_id: int,
        dto: AuthUpdateCredentialsDto,
        session_id: Optional[str] = None
    ) -> None:
        """
        Updates user login and/or password.
        A new password ends every other session of the user; the given current session is written
        again with the new sessions version, so it stays valid.

        Parameters:
        - user_id: User ID.
        - dto: AuthUpdateCredentialsDto object.
        - session_id: Current session ID.

        Returns:
        - None.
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
            dto=user_update_dto
        )

        if dto.new_password and session_id:
            await self.cache_client.set(
                key=self.cache_client.format_key(
                    template=CacheConstants.SESSION_KEY,
                    session_id=session_id
                ),
                value=CacheConstants.SESSION_VALUE.format(
                    user_id=user_id,
                    sessions_version=updated_user.sessions_version
                ),
                expire=CacheConstants.EXPIRATION_1_DAY,
                raise_on_error=True
            )

    async def get_session_user(
        self,
        session_id: str
    ) -> Optional[UserDto]:
        """
        Gets the user of a session.

        The session is valid only while it carries the user's current sessions version; a session
        from before a password change (or in an old format) is deleted.

        Parameters:
        - session_id: Session ID.

        Returns:
        - UserDto: UserDto object, or None if the session is missing or no longer valid.
        """
        key = self.cache_client.format_key(
            template=CacheConstants.SESSION_KEY,
            session_id=session_id
        )

        cached = await self.cache_client.get(
            key=key,
            raise_on_error=True
        )

        if not cached:
            return None

        # Redis returns raw bytes; str(bytes) would give "b'...'" and break the parsing below.
        if isinstance(cached, bytes):
            cached = cached.decode()

        user_id, separator, sessions_version = str(cached).partition(
            CacheConstants.SESSION_VALUE_SEPARATOR
        )

        received_user = None

        if separator and user_id.isdigit():
            received_user = await self.users_service.get_one_by_id(
                user_id=int(user_id)
            )

        if received_user is None or received_user.sessions_version != sessions_version:
            await self.cache_client.delete(
                keys=key
            )

            return None

        await self.cache_client.expire(
            key=key,
            seconds=CacheConstants.EXPIRATION_1_DAY
        )

        return received_user
