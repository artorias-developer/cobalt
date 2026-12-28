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

from domain.enums import LanguageEnum, ThemeEnum
from domain.exceptions import NotFoundError, UnexpectedError
from domain.repositories import AbstractSettingsRepository
from application.clients.caches.shared import CacheConstants
from application.clients.containers.shared import ContainerReference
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

    async def test_language_change_reconnects_every_connection_of_user(
        self, service, settings_repository, users_service_mock, connections_manager
    ):
        users_service_mock.get_one_by_id.return_value = make_user_dto(user_id=2, language=LanguageEnum.EN)
        settings_repository.update_one.return_value = make_settings_entity(user_id=2, language=LanguageEnum.UK)

        await service.update_one(2, SettingsUpdateDto(language=LanguageEnum.UK))

        connections_manager.reconnect_user.assert_awaited_once_with(user_id=2)

    async def test_same_language_does_not_reconnect(
        self, service, settings_repository, users_service_mock, connections_manager
    ):
        users_service_mock.get_one_by_id.return_value = make_user_dto(user_id=2)
        settings_repository.update_one.return_value = make_settings_entity(user_id=2)

        await service.update_one(2, SettingsUpdateDto(theme=ThemeEnum.COBALT_DARK))

        connections_manager.reconnect_user.assert_not_awaited()

    async def test_missing_settings_keep_cache(self, service, cache_client, settings_repository, users_service_mock):
        users_service_mock.get_one_by_id.return_value = make_user_dto(user_id=2)
        settings_repository.update_one.return_value = None

        with pytest.raises(NotFoundError):
            await service.update_one(2, SettingsUpdateDto(theme=ThemeEnum.COBALT_DARK))

        cache_client.invalidate.assert_not_awaited()


class TestClearCache:
    async def test_keeps_sessions_and_reports_errors(self, service, cache_client):
        cache_client.clear.side_effect = UnexpectedError("Error while clearing cache")

        with pytest.raises(UnexpectedError):
            await service.clear_cache()

        cache_client.clear.assert_awaited_once_with(kept_prefixes=["session:"], raise_on_error=True)
        assert CacheConstants.SESSION_KEY.startswith(CacheConstants.SESSION_KEYS_PREFIX)


class TestRemoveUnusedContainers:
    async def test_removes_all_but_protected_containers(self, service, containers_client):
        containers_client.container_list.return_value = [
            ContainerReference(container_id="a", names=["cobalt_server_1"]),
            ContainerReference(container_id="b", names=["cobalt_server_2"])
        ]

        await service._remove_unused_containers(protected={"cobalt_server_1"})

        containers_client.container_remove.assert_awaited_once_with(container_name="b", force=True)

    async def test_failed_removal_does_not_stop_the_others(self, service, containers_client, logger):
        containers_client.container_list.return_value = [
            ContainerReference(container_id="a", names=["cobalt_server_1"]),
            ContainerReference(container_id="b", names=["cobalt_server_2"])
        ]
        containers_client.container_remove.side_effect = [UnexpectedError("docker is down"), None]

        await service._remove_unused_containers(protected=set())

        assert containers_client.container_remove.await_count == 2
        logger.exception.assert_called_once()


class TestMapper:
    def test_settings_keep_the_id_of_their_user(self):
        entity = make_settings_entity(user_id=2)
        entity.id = 7

        dto = SettingsServiceMapper().entity_to_dto(entity=entity)

        assert (dto.id, dto.user_id) == (7, 2)
