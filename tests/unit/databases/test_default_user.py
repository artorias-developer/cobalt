#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

import pytest

from domain.exceptions import AuthenticationError, UnexpectedError
from application.dtos import UserCreateDto, UserUpdateDto
from infrastructure.databases.postgres import _ensure_admin_user

from helpers.factories import make_user_dto


class TestEnsureAdminUser:
    async def test_existing_user_gets_role_back_without_password_reset(self, users_service_mock, logger):
        users_service_mock.get_one_by_login.return_value = make_user_dto(user_id=7, login="admin")
        users_service_mock.update_one.return_value = make_user_dto(user_id=7, login="admin")

        await _ensure_admin_user(
            users_service=users_service_mock, login="admin", password="admin", role_id=1, logger=logger
        )

        users_service_mock.update_one.assert_awaited_once_with(user_id=7, dto=UserUpdateDto(role_id=1))
        users_service_mock.create_one.assert_not_awaited()

    async def test_missing_user_is_created(self, users_service_mock, logger):
        users_service_mock.get_one_by_login.side_effect = AuthenticationError("Invalid login or password")
        users_service_mock.create_one.return_value = make_user_dto(user_id=1, login="admin")

        await _ensure_admin_user(
            users_service=users_service_mock, login="admin", password="admin", role_id=1, logger=logger
        )

        users_service_mock.create_one.assert_awaited_once_with(
            dto=UserCreateDto(login="admin", password="admin", role_id=1)
        )

    async def test_missing_user_is_not_created_without_password(self, users_service_mock, logger):
        users_service_mock.get_one_by_login.side_effect = AuthenticationError("Invalid login or password")

        with pytest.raises(UnexpectedError):
            await _ensure_admin_user(
                users_service=users_service_mock, login="admin", password=None, role_id=1, logger=logger
            )

        users_service_mock.create_one.assert_not_awaited()

    async def test_password_is_never_logged(self, users_service_mock, logger):
        users_service_mock.get_one_by_login.return_value = make_user_dto(user_id=7, login="admin")
        users_service_mock.update_one.return_value = make_user_dto(user_id=7, login="admin")

        await _ensure_admin_user(
            users_service=users_service_mock, login="admin", password="s3cret-pass", role_id=1, logger=logger
        )
        users_service_mock.get_one_by_login.side_effect = AuthenticationError("Invalid login or password")
        users_service_mock.create_one.return_value = make_user_dto(user_id=1, login="admin")
        await _ensure_admin_user(
            users_service=users_service_mock, login="admin", password="s3cret-pass", role_id=1, logger=logger
        )

        logged = " ".join(str(entry) for entry in logger.method_calls)
        assert "s3cret-pass" not in logged
