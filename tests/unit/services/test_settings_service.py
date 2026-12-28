#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Caching of the settings service: settings are embedded in the user, so a change drops the user's cached items.
"""

from unittest.mock import MagicMock, create_autospec

import pytest

from domain.enums import LanguageEnum, ServerStateEnum, ThemeEnum
from domain.exceptions import ConflictError, NotFoundError, UnexpectedError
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
    cache_client, settings_repository, containers_client, servers_service_mock, users_service_mock, connections_manager,
    queue, logger, tmp_path
) -> SettingsService:
    return SettingsService(
        cache_client=cache_client,
        settings_repository=settings_repository,
        settings_mapper=SettingsServiceMapper(),
        containers_client=containers_client,
        servers_service=servers_service_mock,
        users_service=users_service_mock,
        connections_manager=connections_manager,
        queue=queue,
        logger=logger,
        app_containers_dir=tmp_path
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
    async def test_removes_all_but_containers_of_servers(self, service, containers_client, servers_service_mock):
        servers_service_mock.get_states.return_value = {1: ServerStateEnum.INSTALLED}
        containers_client.container_list.return_value = [
            ContainerReference(container_id="a", names=["cobalt_server_1"]),
            ContainerReference(container_id="b", names=["cobalt_server_2"]),
            ContainerReference(container_id="c", names=["cobalt_server_1_installer"])
        ]

        await service._remove_unused_containers()

        # The installer of a server that is already installed is a remain.
        assert [call.kwargs["container_name"] for call in containers_client.container_remove.await_args_list] == ["b", "c"]

    async def test_failed_removal_does_not_stop_the_others(
        self, service, containers_client, servers_service_mock, logger
    ):
        servers_service_mock.get_states.return_value = {}
        containers_client.container_list.return_value = [
            ContainerReference(container_id="a", names=["cobalt_server_1"]),
            ContainerReference(container_id="b", names=["cobalt_server_2"])
        ]
        containers_client.container_remove.side_effect = [UnexpectedError("docker is down"), None]

        await service._remove_unused_containers()

        assert containers_client.container_remove.await_count == 2
        logger.exception.assert_called_once()


class TestClearContainers:
    @pytest.mark.parametrize(
        "state", [ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION, ServerStateEnum.UPGRADING]
    )
    async def test_busy_server_forbids_the_cleanup(self, service, servers_service_mock, queue, state):
        servers_service_mock.get_states.return_value = {1: ServerStateEnum.INSTALLED, 2: state}

        with pytest.raises(ConflictError):
            await service.clear_containers()

        queue.enqueue.assert_not_awaited()

    async def test_server_created_after_the_request_is_kept(
        self, service, servers_service_mock, containers_client, queue, tmp_path
    ):
        servers_service_mock.get_states.return_value = {1: ServerStateEnum.INSTALLED}
        await service.clear_containers()

        for name in ("cobalt_server_1", "cobalt_server_2", "cobalt_server_3"):
            (tmp_path / name).mkdir()

        servers_service_mock.get_states.return_value = {
            1: ServerStateEnum.INSTALLED,
            2: ServerStateEnum.INSTALLATION
        }
        containers_client.container_list.return_value = [
            ContainerReference(container_id="b", names=["cobalt_server_2_installer"]),
            ContainerReference(container_id="c", names=["cobalt_server_3"])
        ]

        await queue.enqueue.await_args.args[0]()

        assert {path.name for path in tmp_path.iterdir()} == {"cobalt_server_1", "cobalt_server_2"}
        containers_client.container_remove.assert_awaited_once_with(container_name="c", force=True)
        # The image of the server that is being installed is not used by a container yet.
        containers_client.image_prune.assert_not_awaited()

    async def test_images_are_removed_without_busy_servers(self, service, servers_service_mock, containers_client):
        servers_service_mock.get_states.return_value = {1: ServerStateEnum.INSTALLED}

        await service._remove_unused_images()

        containers_client.image_prune.assert_awaited_once()


class TestMapper:
    def test_settings_keep_the_id_of_their_user(self):
        entity = make_settings_entity(user_id=2)
        entity.id = 7

        dto = SettingsServiceMapper().entity_to_dto(entity=entity)

        assert (dto.id, dto.user_id) == (7, 2)
