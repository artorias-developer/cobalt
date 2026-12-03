#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Caching of the settings service: settings are embedded in the user, so a change drops the user's cached items.
"""

from pathlib import Path
from unittest.mock import MagicMock, create_autospec

import pytest

from domain.enums import ThemeEnum
from domain.exceptions import NotFoundError
from domain.repositories import AbstractSettingsRepository
from application.mappers import SettingsServiceMapper
from application.services import SettingsService
from application.dtos import SettingsUpdateDto

from helpers.factories import make_settings_entity, make_user_dto


@pytest.fixture
def settings_repository() -> MagicMock:
    return create_autospec(AbstractSettingsRepository, instance=True)


@pytest.fixture
def service(
    cache_client, settings_repository, containers_client, users_service_mock, connections_manager, queue, logger
) -> SettingsService:
    return SettingsService(
        cache_client=cache_client,
        settings_repository=settings_repository,
        settings_mapper=SettingsServiceMapper(),
        containers_client=containers_client,
        servers_service=MagicMock(),
        users_service=users_service_mock,
        connections_manager=connections_manager,
        queue=queue,
        logger=logger,
        app_containers_dir=Path("/unused")
    )


class TestUpdateOne:
    async def test_drops_user_items_and_users_pages(self, service, cache_client, settings_repository, users_service_mock):
        users_service_mock.get_one_by_id.return_value = make_user_dto(user_id=2)
        settings_repository.update_one.return_value = make_settings_entity(user_id=2)

        await service.update_one(2, SettingsUpdateDto(theme=ThemeEnum.COBALT_DARK))

        cache_client.invalidate.assert_awaited_once_with(
            tags=["users:tag:user:2"],
            version_keys=["users:version"]
        )

    async def test_missing_settings_keep_cache(self, service, cache_client, settings_repository, users_service_mock):
        users_service_mock.get_one_by_id.return_value = make_user_dto(user_id=2)
        settings_repository.update_one.return_value = None

        with pytest.raises(NotFoundError):
            await service.update_one(2, SettingsUpdateDto(theme=ThemeEnum.COBALT_DARK))

        cache_client.invalidate.assert_not_awaited()
