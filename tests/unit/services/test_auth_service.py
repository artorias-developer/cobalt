#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from hashlib import sha256
from unittest.mock import AsyncMock

import pytest

from domain.exceptions import (
    AuthenticationError,
    ConflictError,
    NotFoundError,
    UnexpectedError,
    ValidationError
)
from application.services import AuthService
from application.clients.caches.shared import CacheConstants
from application.dtos import (
    AuthLoginDto,
    AuthSessionDto,
    AuthUpdateCredentialsDto,
    UserUpdateDto
)
from infrastructure.clients.caches.redis import RedisClient

from helpers.factories import make_user_dto, make_user_credentials_dto


@pytest.fixture
def service(cache_client, users_service_mock, hasher, connections_manager) -> AuthService:
    return AuthService(
        cache_client=cache_client,
        users_service=users_service_mock,
        hasher=hasher,
        connections_manager=connections_manager
    )


def session_key(session_id: str) -> str:
    return f"session:{sha256(session_id.encode()).hexdigest()}"


def make_redis_service(redis, users_service, hasher, connections_manager, logger) -> AuthService:
    """
    Builds the service on the real cache client with a fake Redis connection.
    """
    cache_client = RedisClient(logger=logger, redis_url="redis://unused")
    cache_client._redis_client = redis

    return AuthService(
        cache_client=cache_client,
        users_service=users_service,
        hasher=hasher,
        connections_manager=connections_manager
    )


class TestLogin:
    async def test_uses_uncached_credentials(self, service, users_service_mock):
        users_service_mock.get_credentials_by_login.return_value = make_user_credentials_dto(user_id=5)

        await service.login(AuthLoginDto(login="john_doe", password="Secret123"))

        users_service_mock.get_credentials_by_login.assert_awaited_once_with(login="john_doe")
        users_service_mock.get_one_by_login.assert_not_awaited()

    async def test_creates_session_for_valid_credentials(self, service, cache_client, users_service_mock, hasher):
        users_service_mock.get_credentials_by_login.return_value = make_user_credentials_dto(user_id=5)

        result = await service.login(AuthLoginDto(login="john_doe", password="Secret123"))

        assert isinstance(result, AuthSessionDto)
        assert len(result.session_id) >= 32
        hasher.verify.assert_called_once_with(plain="Secret123", hashed="hashed", salt="salt")
        cache_client.set.assert_awaited_once_with(
            key=session_key(result.session_id),
            value="5:sessions-version",
            expire=CacheConstants.EXPIRATION_1_DAY,
            raise_on_error=True
        )
        cache_client.delete.assert_not_awaited()

    async def test_generates_unique_session_ids(self, service, users_service_mock):
        users_service_mock.get_credentials_by_login.return_value = make_user_credentials_dto()
        dto = AuthLoginDto(login="john_doe", password="Secret123")

        first = await service.login(dto)
        second = await service.login(dto)

        assert first.session_id != second.session_id

    async def test_drops_previous_session(self, service, cache_client, users_service_mock):
        users_service_mock.get_credentials_by_login.return_value = make_user_credentials_dto()

        await service.login(AuthLoginDto(login="john_doe", password="Secret123"), old_session_id="old")

        cache_client.delete.assert_awaited_once_with(keys=session_key("old"))

    async def test_wrong_password_raises_and_creates_no_session(self, service, cache_client, users_service_mock, hasher):
        users_service_mock.get_credentials_by_login.return_value = make_user_credentials_dto()
        hasher.verify.return_value = False

        with pytest.raises(AuthenticationError):
            await service.login(AuthLoginDto(login="john_doe", password="wrong_pass"))

        cache_client.set.assert_not_awaited()

    async def test_unknown_user_propagates_authentication_error(self, service, users_service_mock):
        users_service_mock.get_credentials_by_login.side_effect = AuthenticationError("Invalid login or password")

        with pytest.raises(AuthenticationError):
            await service.login(AuthLoginDto(login="ghost", password="Secret123"))

    @pytest.mark.parametrize(
        ("login", "password"),
        [("", "Secret123"), ("bad<login>", "Secret123"), ("john_doe", "ab")]
    )
    async def test_invalid_input_fails_before_lookup(self, service, users_service_mock, login, password):
        with pytest.raises(ValidationError):
            await service.login(AuthLoginDto(login=login, password=password))

        users_service_mock.get_credentials_by_login.assert_not_awaited()


class TestLogout:
    async def test_deletes_session_key(self, service, cache_client):
        await service.logout("abc")

        cache_client.delete.assert_awaited_once_with(keys=session_key("abc"), raise_on_error=True)

    @pytest.mark.parametrize("failing", ["get", "delete"])
    async def test_failed_logout_is_reported_and_does_not_log_session_id(
        self, users_service_mock, hasher, connections_manager, logger, failing
    ):
        redis = AsyncMock()
        redis.get.return_value = b"8:sessions-version"
        getattr(redis, failing).side_effect = ConnectionError("down")
        service = make_redis_service(redis, users_service_mock, hasher, connections_manager, logger)

        with pytest.raises(UnexpectedError):
            await service.logout("secret-id")

        connections_manager.reconnect_user.assert_not_awaited()
        assert "secret-id" not in str(logger.mock_calls)

    async def test_reconnects_user_after_session_is_deleted(self, service, cache_client, connections_manager):
        cache_client.get.return_value = b"8:sessions-version"

        async def reconnect_user(user_id):
            cache_client.delete.assert_awaited_once_with(keys=session_key("abc"), raise_on_error=True)

        connections_manager.reconnect_user.side_effect = reconnect_user

        await service.logout("abc")

        connections_manager.reconnect_user.assert_awaited_once_with(user_id=8)

    async def test_unknown_session_reconnects_nobody(self, service, connections_manager):
        await service.logout("abc")

        connections_manager.reconnect_user.assert_not_awaited()


class TestGetSessionUser:
    async def test_session_id_is_never_a_key_or_in_logs(
        self, users_service_mock, hasher, connections_manager, logger
    ):
        redis = AsyncMock()
        redis.get.return_value = b"8:sessions-version"
        redis.expire.side_effect = ConnectionError("down")
        users_service_mock.get_one_by_id.return_value = make_user_dto(user_id=8)
        service = make_redis_service(redis, users_service_mock, hasher, connections_manager, logger)

        await service.get_session_user("secret-id")

        logger.exception.assert_called_once()
        assert "secret-id" not in str(logger.mock_calls)
        assert "secret-id" not in str(redis.mock_calls)

    async def test_session_of_deleted_user_is_rejected_and_deleted(self, service, cache_client, users_service_mock):
        cache_client.get.return_value = "8:sessions-version"
        users_service_mock.get_one_by_id.side_effect = NotFoundError("User {user_id} not found", user_id=8)

        assert await service.get_session_user("abc") is None

        cache_client.delete.assert_awaited_once_with(keys=session_key("abc"))

    async def test_returns_user_and_extends_ttl(self, service, cache_client, users_service_mock):
        user = make_user_dto(user_id=8)
        cache_client.get.return_value = "8:sessions-version"
        users_service_mock.get_one_by_id.return_value = user

        result = await service.get_session_user("abc")

        assert result == user
        cache_client.get.assert_awaited_once_with(key=session_key("abc"), raise_on_error=True)
        cache_client.expire.assert_awaited_once_with(key=session_key("abc"), seconds=CacheConstants.EXPIRATION_1_DAY)
        users_service_mock.get_one_by_id.assert_awaited_once_with(user_id=8)

    async def test_accepts_session_value_as_bytes(self, service, cache_client, users_service_mock):
        user = make_user_dto(user_id=8)
        cache_client.get.return_value = b"8:sessions-version"
        users_service_mock.get_one_by_id.return_value = user

        assert await service.get_session_user("abc") == user

        users_service_mock.get_one_by_id.assert_awaited_once_with(user_id=8)
        cache_client.delete.assert_not_awaited()

    async def test_session_from_before_password_change_is_rejected_and_deleted(
        self, service, cache_client, users_service_mock
    ):
        cache_client.get.return_value = "8:old-version"
        users_service_mock.get_one_by_id.return_value = make_user_dto(user_id=8, sessions_version="new-version")

        assert await service.get_session_user("abc") is None

        cache_client.delete.assert_awaited_once_with(keys=session_key("abc"))
        cache_client.expire.assert_not_awaited()

    async def test_session_in_old_format_is_rejected_and_deleted(self, service, cache_client, users_service_mock):
        cache_client.get.return_value = "8"

        assert await service.get_session_user("abc") is None

        cache_client.delete.assert_awaited_once_with(keys=session_key("abc"))
        users_service_mock.get_one_by_id.assert_not_awaited()

    async def test_returns_none_for_unknown_session(self, service, cache_client, users_service_mock):
        cache_client.get.return_value = None

        assert await service.get_session_user("missing") is None

        cache_client.expire.assert_not_awaited()
        users_service_mock.get_one_by_id.assert_not_awaited()


class TestUpdateCredentials:
    async def test_updates_login_only(self, service, users_service_mock, hasher):
        users_service_mock.get_credentials_by_id.return_value = make_user_credentials_dto(user_id=1)

        await service.update_credentials(1, AuthUpdateCredentialsDto(login="new_login"))

        hasher.verify.assert_not_called()
        users_service_mock.update_one.assert_awaited_once_with(
            user_id=1,
            dto=UserUpdateDto(login="new_login", password=None),
            with_reconnect=False
        )

    async def test_updates_password_when_old_one_matches(self, service, users_service_mock, hasher):
        users_service_mock.get_credentials_by_id.return_value = make_user_credentials_dto(user_id=1)

        await service.update_credentials(
            1, AuthUpdateCredentialsDto(old_password="OldPass1", new_password="NewPass1")
        )

        hasher.verify.assert_called_once_with(plain="OldPass1", hashed="hashed", salt="salt")
        users_service_mock.update_one.assert_awaited_once_with(
            user_id=1,
            dto=UserUpdateDto(login=None, password="NewPass1"),
            with_reconnect=False
        )

    async def test_new_password_keeps_current_session_with_new_version(
        self, service, users_service_mock, cache_client
    ):
        users_service_mock.get_credentials_by_id.return_value = make_user_credentials_dto(user_id=1)
        users_service_mock.update_one.return_value = make_user_dto(user_id=1, sessions_version="new-version")

        await service.update_credentials(
            1, AuthUpdateCredentialsDto(old_password="OldPass1", new_password="NewPass1"), session_id="current"
        )

        cache_client.set.assert_awaited_once_with(
            key=session_key("current"),
            value="1:new-version",
            expire=CacheConstants.EXPIRATION_1_DAY,
            raise_on_error=True
        )

    async def test_login_change_does_not_touch_session(self, service, users_service_mock, cache_client):
        users_service_mock.get_credentials_by_id.return_value = make_user_credentials_dto(user_id=1)
        users_service_mock.update_one.return_value = make_user_dto(user_id=1)

        await service.update_credentials(1, AuthUpdateCredentialsDto(login="new_login"), session_id="current")

        cache_client.set.assert_not_awaited()

    async def test_requires_old_password(self, service, users_service_mock):
        users_service_mock.get_credentials_by_id.return_value = make_user_credentials_dto()

        with pytest.raises(ValidationError):
            await service.update_credentials(1, AuthUpdateCredentialsDto(new_password="NewPass1"))

        users_service_mock.update_one.assert_not_awaited()

    async def test_rejects_wrong_old_password(self, service, users_service_mock, hasher):
        users_service_mock.get_credentials_by_id.return_value = make_user_credentials_dto()
        hasher.verify.return_value = False

        with pytest.raises(ConflictError):
            await service.update_credentials(
                1, AuthUpdateCredentialsDto(old_password="WrongPass", new_password="NewPass1")
            )

        users_service_mock.update_one.assert_not_awaited()

    async def test_new_password_reconnects_only_after_session_is_written(
        self, service, users_service_mock, cache_client, connections_manager
    ):
        users_service_mock.get_credentials_by_id.return_value = make_user_credentials_dto(user_id=1)
        users_service_mock.update_one.return_value = make_user_dto(user_id=1, sessions_version="new-version")

        async def reconnect_user(user_id):
            cache_client.set.assert_awaited_once()

        connections_manager.reconnect_user.side_effect = reconnect_user

        await service.update_credentials(
            1,
            AuthUpdateCredentialsDto(old_password="OldPass1", new_password="NewPass1"),
            session_id="current"
        )

        connections_manager.reconnect_user.assert_awaited_once_with(user_id=1)
