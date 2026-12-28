#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import CancelledError
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from shutil import which
from subprocess import run
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, call, create_autospec, sentinel

import pytest
from orjson import loads

from domain.enums import ServerStateEnum
from domain.exceptions import ConflictError, NotFoundError, UnexpectedError, ValidationError
from domain.value_objects import Batch, LoaderVersion, ServerName
from domain.entities import ServerCreateEntity, ServerUpdateEntity, ServersPageEntity
from application.contracts.queues import AbstractQueue
from application.mappers import (
    AttributesServiceMapper,
    GamesServiceMapper,
    LoadersServiceMapper,
    ServersServiceMapper
)
from application.services import ServersService
from application.clients.containers.shared import ContainerConstants, ContainerStatus
from application.clients.caches.shared import CacheConstants
from application.dtos import (
    ServersGetPageDto,
    ServerCreateDto,
    ServerUpdateDto,
    ServerUpgradeDto,
    ServerExecuteDto
)

from helpers.factories import make_game_dto, make_loader_dto, make_server_entity, make_server_dto


RUNTIME = ContainerConstants.SERVER_RUNTIME_KEY.format(server_id=1)


@pytest.fixture
def loader() -> MagicMock:
    loader = MagicMock()
    loader.get_download_link = AsyncMock(return_value="https://example.test/server.jar")
    loader.servers_service = SimpleNamespace(
        is_upgrade_supported=True, create=AsyncMock(), upgrade=AsyncMock(), delete=AsyncMock(), cancel=AsyncMock()
    )
    return loader


@pytest.fixture
def game_module(loader, containers_client) -> SimpleNamespace:
    return SimpleNamespace(
        name="minecraft",
        loaders={"vanilla": loader},
        container=SimpleNamespace(clients=SimpleNamespace(containers=containers_client))
    )


@pytest.fixture
def deletion_queue() -> MagicMock:
    return create_autospec(AbstractQueue, instance=True)


@pytest.fixture
def service(
    cache_client, connections_manager, servers_repository, games_service_mock, loaders_service_mock,
    transactions_manager, queue, deletion_queue, game_module
) -> ServersService:
    loaders_mapper = LoadersServiceMapper()
    games_service_mock.get_one_by_id.return_value = make_game_dto()

    return ServersService(
        cache_client=cache_client,
        connections_manager=connections_manager,
        servers_repository=servers_repository,
        servers_mapper=ServersServiceMapper(
            attributes_mapper=AttributesServiceMapper(),
            games_mapper=GamesServiceMapper(loaders_mapper=loaders_mapper),
            loaders_mapper=loaders_mapper
        ),
        games_service=games_service_mock,
        loaders_service=loaders_service_mock,
        transactions_manager=transactions_manager,
        queue=queue,
        deletion_queue=deletion_queue,
        game_modules={"minecraft": game_module}
    )


class TestRead:
    async def test_get_page_caches_result(self, service, cache_client, servers_repository):
        servers_repository.get_page.return_value = ServersPageEntity(
            servers=[make_server_entity()], total=1, page=1, pages=1
        )

        result = await service.get_page(ServersGetPageDto(page=1))

        assert result.servers[0].name == "survival"
        arguments = cache_client.get_page.await_args.kwargs
        assert arguments["key_template"] == CacheConstants.SERVERS_PAGE_KEY
        assert arguments["version_key"] == "servers:version"

    async def test_get_page_empty_raises(self, service, servers_repository):
        servers_repository.get_page.return_value = ServersPageEntity(servers=[], total=0, page=1, pages=0)

        with pytest.raises(NotFoundError):
            await service.get_page(ServersGetPageDto(page=1))

    async def test_get_one_from_cache(self, service, cache_values, servers_repository):
        cache_values["servers:item:id:1"] = make_server_dto(server_id=1).model_dump_json()

        result = await service.get_one_by_id(1)

        assert result.id == 1
        servers_repository.get_one_by_id.assert_not_awaited()

    async def test_get_one_caches_with_game_tag(self, service, cache_client, servers_repository):
        servers_repository.get_one_by_id.return_value = make_server_entity()

        await service.get_one_by_id(1)

        arguments = cache_client.get_item.await_args.kwargs
        assert arguments["key"] == "servers:item:id:1"
        assert arguments["version_key"] == "servers:version"
        set_arguments = cache_client.set_item.await_args.kwargs
        assert set_arguments["tags"] == ["servers:tag:game:1"]

    async def test_get_one_keeps_game_without_loaders(self, service, cache_client, servers_repository):
        servers_repository.get_one_by_id.return_value = make_server_entity()

        result = await service.get_one_by_id(1)

        cached = loads(cache_client.set_item.await_args.kwargs["value"].model_dump_json())
        assert "loaders" not in cached["game"]
        assert "loaders" not in result.game.model_dump()
        assert result.loader.versions == ["1.2.0", "1.1.0", "1.0.0"]

    async def test_get_one_missing_raises(self, service, servers_repository):
        servers_repository.get_one_by_id.return_value = None

        with pytest.raises(NotFoundError):
            await service.get_one_by_id(1)


class TestCreate:
    DTO = ServerCreateDto(name="survival", game_id=1, loader_id=1, version="1.0.0")

    async def test_creates_in_transaction_and_enqueues_install(
        self, service, loaders_service_mock, servers_repository, cache_client, queue, loader
    ):
        loaders_service_mock.get_one_by_id.return_value = make_loader_dto()
        servers_repository.create_one.return_value = make_server_entity(state=ServerStateEnum.PENDING)

        result = await service.create_one(self.DTO)

        loaders_service_mock.get_one_by_id.assert_awaited_once_with(game_id=1, loader_id=1)
        servers_repository.create_one.assert_awaited_once_with(
            entity=ServerCreateEntity(
                name=ServerName("survival"), game_id=1, loader_id=1, version=LoaderVersion("1.0.0")
            ),
            session=sentinel.session
        )
        loader.get_download_link.assert_awaited_once_with(version="1.0.0")
        cache_client.invalidate.assert_awaited_once_with(version_keys=["servers:version"])
        queue.enqueue.assert_awaited_once_with(
            service._run_server_task,
            task_key="servers:1",
            operation=loader.servers_service.create,
            server_id=1,
            version="1.0.0",
            download_link="https://example.test/server.jar"
        )
        assert result.state == ServerStateEnum.PENDING

    async def test_unknown_version_is_rejected_before_db(self, service, loaders_service_mock, servers_repository):
        loaders_service_mock.get_one_by_id.return_value = make_loader_dto()

        with pytest.raises(NotFoundError):
            await service.create_one(ServerCreateDto(name="s", game_id=1, loader_id=1, version="9.9.9"))

        servers_repository.create_one.assert_not_awaited()

    async def test_loader_without_download_link(self, service, loaders_service_mock, servers_repository, queue, loader):
        loaders_service_mock.get_one_by_id.return_value = make_loader_dto()
        servers_repository.create_one.return_value = make_server_entity()
        loader.get_download_link.side_effect = NotImplementedError

        await service.create_one(self.DTO)

        assert queue.enqueue.await_args.kwargs["download_link"] is None

    async def test_download_link_is_fetched_before_transaction(
        self, service, loaders_service_mock, servers_repository, loader, transactions_manager
    ):
        loaders_service_mock.get_one_by_id.return_value = make_loader_dto()
        servers_repository.create_one.return_value = make_server_entity()

        async def get_download_link(version):
            assert transactions_manager.__aenter__.await_count == 0
            return "https://example.test/server.jar"

        loader.get_download_link.side_effect = get_download_link

        await service.create_one(self.DTO)

        loader.get_download_link.assert_awaited_once_with(version="1.0.0")
        transactions_manager.__aenter__.assert_awaited_once()

    async def test_download_link_failure_aborts_before_transaction(
        self, service, loaders_service_mock, servers_repository, queue, cache_client, loader, transactions_manager
    ):
        loaders_service_mock.get_one_by_id.return_value = make_loader_dto()
        loader.get_download_link.side_effect = ConnectionError("github is down")

        with pytest.raises(ConnectionError):
            await service.create_one(self.DTO)

        transactions_manager.__aenter__.assert_not_awaited()
        servers_repository.create_one.assert_not_awaited()
        queue.enqueue.assert_not_awaited()
        cache_client.invalidate.assert_not_awaited()

    async def test_unknown_game_module_raises(
        self, service, games_service_mock, loaders_service_mock, servers_repository, queue
    ):
        loaders_service_mock.get_one_by_id.return_value = make_loader_dto()
        games_service_mock.get_one_by_id.return_value = make_game_dto(name="terraria")

        with pytest.raises(NotFoundError) as exc_info:
            await service.create_one(self.DTO)

        assert exc_info.value.kwargs == {"name": "terraria"}
        servers_repository.create_one.assert_not_awaited()
        queue.enqueue.assert_not_awaited()


class TestUpgrade:
    @pytest.fixture
    def server_on(self, servers_repository):
        def _server_on(version="1.0.0", state=ServerStateEnum.INSTALLED, versions=None):
            entity = make_server_entity(version=version, state=state)
            if versions is not None:
                entity.loader.versions = [LoaderVersion(v) for v in versions]
            servers_repository.get_one_by_id.return_value = entity
            servers_repository.update_many_states.return_value = [entity.id]
            return entity
        return _server_on

    async def test_download_link_is_fetched_before_transaction(
        self, service, server_on, servers_repository, loader, transactions_manager
    ):
        server_on("1.0.0")

        async def get_download_link(version):
            assert transactions_manager.__aenter__.await_count == 0
            return "https://example.test/server.jar"

        loader.get_download_link.side_effect = get_download_link

        await service.upgrade_one(1, ServerUpgradeDto(version="1.2.0"))

        loader.get_download_link.assert_awaited_once_with(version="1.2.0")
        transactions_manager.__aenter__.assert_awaited_once()

    async def test_download_link_failure_aborts_upgrade_before_transaction(
        self, service, server_on, servers_repository, loader, transactions_manager, queue
    ):
        server_on("1.0.0")
        loader.get_download_link.side_effect = ConnectionError("github is down")

        with pytest.raises(ConnectionError):
            await service.upgrade_one(1, ServerUpgradeDto(version="1.2.0"))

        transactions_manager.__aenter__.assert_not_awaited()
        servers_repository.update_many_states.assert_not_awaited()
        queue.enqueue.assert_not_awaited()

    async def test_upgrades_to_newer_version(self, service, server_on, servers_repository, queue, loader, cache_client):
        server_on("1.0.0")

        await service.upgrade_one(1, ServerUpgradeDto(version="1.2.0"))

        # Only the state changes: the upgrade task writes the new version after it succeeds.
        servers_repository.update_one.assert_not_awaited()
        servers_repository.update_many_states.assert_awaited_once_with(
            from_states=[
                ServerStateEnum.INSTALLED,
                ServerStateEnum.UPGRADE_FAILED,
                ServerStateEnum.UPGRADE_CANCELED
            ],
            to_state=ServerStateEnum.UPGRADING,
            server_ids=Batch([1]),
            session=sentinel.session
        )
        cache_client.invalidate.assert_awaited_once_with(
            keys=["servers:item:id:1"],
            tags=[],
            version_keys=["servers:version"]
        )
        queue.enqueue.assert_awaited_once_with(
            service._run_server_task,
            task_key="servers:1",
            operation=loader.servers_service.upgrade,
            server_id=1,
            version="1.2.0",
            download_link="https://example.test/server.jar"
        )

    @pytest.mark.parametrize(
        ("current", "target", "error"),
        [
            ("1.0.0", "1.0.0", ConflictError),  # same version
            ("1.2.0", "1.0.0", ConflictError),  # downgrade
            ("1.0.0", "2.0.0", NotFoundError)   # unknown version
        ]
    )
    async def test_rejects_invalid_target(self, service, server_on, servers_repository, current, target, error):
        server_on(current)

        with pytest.raises(error):
            await service.upgrade_one(1, ServerUpgradeDto(version=target))

        servers_repository.update_many_states.assert_not_awaited()

    async def test_rejects_game_without_upgrade(self, service, server_on, servers_repository, queue, loader):
        server_on("1.0.0")
        loader.servers_service.is_upgrade_supported = False

        with pytest.raises(ConflictError):
            await service.upgrade_one(1, ServerUpgradeDto(version="1.2.0"))

        servers_repository.update_many_states.assert_not_awaited()
        queue.enqueue.assert_not_awaited()

    async def test_state_changed_during_request(self, service, server_on, servers_repository, queue, cache_client):
        # For example, the deletion of the server has started while the download link was requested.
        server_on("1.0.0")
        servers_repository.update_many_states.return_value = []

        with pytest.raises(ConflictError):
            await service.upgrade_one(1, ServerUpgradeDto(version="1.2.0"))

        cache_client.invalidate.assert_not_awaited()
        queue.enqueue.assert_not_awaited()

    async def test_server_on_removed_version_can_upgrade_to_any_listed(self, service, server_on, servers_repository):
        server_on("0.9.0")

        await service.upgrade_one(1, ServerUpgradeDto(version="1.0.0"))

        servers_repository.update_many_states.assert_awaited_once()

    async def test_latest_only_loader(self, service, server_on, servers_repository):
        server_on("latest", versions=["latest"])

        await service.upgrade_one(1, ServerUpgradeDto(version="latest"))

        with pytest.raises(NotFoundError):
            await service.upgrade_one(1, ServerUpgradeDto(version="1.0.0"))

    @pytest.mark.parametrize(
        "state",
        [
            ServerStateEnum.PENDING,
            ServerStateEnum.INSTALLATION,
            ServerStateEnum.UPGRADING,
            ServerStateEnum.DELETING,
            ServerStateEnum.DELETE_FAILED,
            ServerStateEnum.INSTALL_FAILED,
            ServerStateEnum.INSTALL_CANCELED
        ]
    )
    async def test_busy_or_not_installed_server_cannot_upgrade(self, service, server_on, servers_repository, state):
        server_on("1.0.0", state=state)

        with pytest.raises(ConflictError):
            await service.upgrade_one(1, ServerUpgradeDto(version="1.2.0"))

        servers_repository.update_many_states.assert_not_awaited()


class TestUpdate:
    async def test_updates_name_and_invalidates_cache(self, service, servers_repository, cache_client):
        servers_repository.update_one.return_value = make_server_entity()

        await service.update_one(1, ServerUpdateDto(name="creative"))

        servers_repository.update_one.assert_awaited_once_with(
            entity=ServerUpdateEntity(id=1, name=ServerName("creative"))
        )
        cache_client.invalidate.assert_awaited_once_with(
            keys=["servers:item:id:1"],
            tags=[],
            version_keys=["servers:version"]
        )

    async def test_missing_server_raises(self, service, servers_repository, cache_client):
        servers_repository.update_one.return_value = None

        with pytest.raises(NotFoundError):
            await service.update_one(1, ServerUpdateDto(name="creative"))

        cache_client.invalidate.assert_not_awaited()


class TestFailStuck:
    async def test_moves_busy_states_to_failed_in_one_transaction(
        self, service, servers_repository, transactions_manager, cache_client
    ):
        servers_repository.update_many_states.side_effect = [[1, 2], [3]]
        updated_before = datetime(2026, 1, 1, tzinfo=timezone.utc)

        result = await service.fail_stuck(updated_before=updated_before)

        assert result == [1, 2, 3]
        assert servers_repository.update_many_states.await_args_list == [
            call(
                from_states=[ServerStateEnum.PENDING, ServerStateEnum.INSTALLATION],
                to_state=ServerStateEnum.INSTALL_FAILED,
                updated_before=updated_before,
                server_ids=None,
                session=sentinel.session
            ),
            call(
                from_states=[ServerStateEnum.UPGRADING],
                to_state=ServerStateEnum.UPGRADE_FAILED,
                updated_before=updated_before,
                server_ids=None,
                session=sentinel.session
            )
        ]
        transactions_manager.__aenter__.assert_awaited_once()
        arguments = cache_client.invalidate.await_args.kwargs
        assert arguments["keys"] == ["servers:item:id:1", "servers:item:id:2", "servers:item:id:3"]
        assert arguments["version_keys"] == ["servers:version"]

    async def test_stops_only_the_tasks_of_stuck_servers_and_tells_subscribers(
        self, service, servers_repository, queue, connections_manager
    ):
        fresh = make_server_entity(server_id=1, state=ServerStateEnum.INSTALLATION)
        stuck = replace(
            make_server_entity(server_id=2, state=ServerStateEnum.INSTALLATION),
            updated_at=fresh.updated_at - timedelta(hours=4)
        )
        servers_repository.get_many_by_state.side_effect = lambda state: (
            [fresh, stuck] if state == ServerStateEnum.INSTALLATION else []
        )
        servers_repository.update_many_states.side_effect = [[2], []]

        await service.fail_stuck(updated_before=fresh.updated_at - timedelta(hours=3))

        queue.cancel.assert_awaited_once_with(task_key="servers:2")
        message = connections_manager.send_to_room.await_args.kwargs["data"]
        assert message["data"] == {"server_id": 2, "state": ServerStateEnum.INSTALL_FAILED}

    async def test_nothing_stuck_keeps_cache(self, service, servers_repository, cache_client):
        servers_repository.update_many_states.side_effect = [[], []]

        result = await service.fail_stuck()

        assert result == []
        assert servers_repository.update_many_states.await_args_list[0].kwargs["updated_before"] is None
        cache_client.invalidate.assert_not_awaited()
        servers_repository.get_page.assert_not_awaited()


class TestDelete:
    @pytest.fixture(autouse=True)
    def changed_states(self, servers_repository):
        async def update_many_states(server_ids, **_):
            return list(server_ids.value)

        servers_repository.update_many_states.side_effect = update_many_states

    async def test_delete_one_marks_server_and_keeps_row(
        self, service, servers_repository, cache_client, connections_manager, deletion_queue
    ):
        server = make_server_entity()
        servers_repository.get_one_by_id.return_value = server

        await service.delete_one(1)

        arguments = servers_repository.update_many_states.await_args.kwargs
        assert arguments["to_state"] == ServerStateEnum.DELETING
        assert arguments["server_ids"] == Batch([1])
        assert arguments["session"] is sentinel.session
        servers_repository.delete_one.assert_not_awaited()
        cache_client.invalidate.assert_awaited_once_with(
            keys=["servers:item:id:1"], tags=[], version_keys=["servers:version"]
        )
        assert connections_manager.send_to_room.await_args.kwargs["data"]["data"] == {
            "server_id": 1, "state": ServerStateEnum.DELETING
        }
        deletion_queue.enqueue.assert_awaited_once_with(service._delete_server, server=server)

    async def test_failed_deletion_can_be_started_again(self, service, servers_repository, deletion_queue):
        servers_repository.get_one_by_id.return_value = make_server_entity(state=ServerStateEnum.DELETE_FAILED)

        await service.delete_one(1)

        assert ServerStateEnum.DELETE_FAILED in servers_repository.update_many_states.await_args.kwargs["from_states"]
        deletion_queue.enqueue.assert_awaited_once()

    @pytest.mark.parametrize(
        "state",
        [
            ServerStateEnum.PENDING,
            ServerStateEnum.INSTALLATION,
            ServerStateEnum.UPGRADING,
            ServerStateEnum.DELETING
        ]
    )
    async def test_busy_server_cannot_be_deleted(self, service, servers_repository, deletion_queue, state):
        servers_repository.get_one_by_id.return_value = make_server_entity(server_id=2, state=state)
        servers_repository.get_many_by_ids.return_value = [
            make_server_entity(server_id=1),
            make_server_entity(server_id=2, state=state)
        ]

        with pytest.raises(ConflictError):
            await service.delete_one(2)

        with pytest.raises(ConflictError):
            await service.delete_many([1, 2])

        servers_repository.update_many_states.assert_not_awaited()
        deletion_queue.enqueue.assert_not_awaited()

    async def test_state_changed_in_the_meantime(self, service, servers_repository, deletion_queue):
        servers_repository.get_one_by_id.return_value = make_server_entity()
        servers_repository.update_many_states.side_effect = None
        servers_repository.update_many_states.return_value = []

        with pytest.raises(ConflictError):
            await service.delete_one(1)

        deletion_queue.enqueue.assert_not_awaited()

    async def test_delete_one_missing(self, service, servers_repository):
        servers_repository.get_one_by_id.return_value = None

        with pytest.raises(NotFoundError):
            await service.delete_one(1)

    async def test_delete_many_enqueues_every_server(self, service, servers_repository, deletion_queue):
        servers = [make_server_entity(server_id=1), make_server_entity(server_id=2)]
        servers_repository.get_many_by_ids.return_value = servers

        await service.delete_many([1, 2])

        assert servers_repository.update_many_states.await_args.kwargs["server_ids"] == Batch([1, 2])
        assert [enqueued.kwargs["server"] for enqueued in deletion_queue.enqueue.await_args_list] == servers

    @pytest.mark.parametrize("unknown", [{"game_name": "terraria"}, {"loader_name": "paper"}])
    async def test_nothing_is_deleted_without_game_module(self, service, servers_repository, deletion_queue, unknown):
        server = make_server_entity(server_id=2, **unknown)
        servers_repository.get_one_by_id.return_value = server
        servers_repository.get_many_by_ids.return_value = [make_server_entity(server_id=1), server]

        with pytest.raises(NotFoundError):
            await service.delete_one(2)

        with pytest.raises(NotFoundError):
            await service.delete_many([1, 2])

        servers_repository.update_many_states.assert_not_awaited()
        deletion_queue.enqueue.assert_not_awaited()

    async def test_delete_many_none_found(self, service, servers_repository):
        servers_repository.get_many_by_ids.return_value = []

        with pytest.raises(NotFoundError):
            await service.delete_many([1])

    async def test_delete_many_rejects_empty_batch(self, service, servers_repository):
        with pytest.raises(ValidationError):
            await service.delete_many([])

        servers_repository.get_many_by_ids.assert_not_awaited()


class TestDeletionTask:
    async def test_row_is_deleted_after_cleanup(
        self, service, servers_repository, cache_client, connections_manager, loader
    ):
        async def delete(server_id):
            servers_repository.delete_one.assert_not_awaited()

        loader.servers_service.delete.side_effect = delete

        await service._delete_server(server=make_server_entity())

        loader.servers_service.delete.assert_awaited_once_with(server_id=1)
        servers_repository.delete_one.assert_awaited_once_with(server_id=1)
        cache_client.invalidate.assert_awaited_once_with(
            keys=["servers:item:id:1"],
            tags=["attributes:tag:server:1"],
            version_keys=["servers:version", "attributes:version:1"]
        )
        assert connections_manager.send_to_room.await_args.kwargs["data"]["data"] == {"server_id": 1, "deleted": True}

    async def test_failed_cleanup_keeps_row(self, service, servers_repository, connections_manager, loader):
        loader.servers_service.delete.side_effect = UnexpectedError("docker is down")
        servers_repository.update_one.return_value = make_server_entity(state=ServerStateEnum.DELETE_FAILED)

        with pytest.raises(UnexpectedError):
            await service._delete_server(server=make_server_entity())

        assert servers_repository.update_one.await_args.kwargs["entity"].state == ServerStateEnum.DELETE_FAILED
        servers_repository.delete_one.assert_not_awaited()
        assert connections_manager.send_to_room.await_args.kwargs["data"]["data"] == {
            "server_id": 1, "state": ServerStateEnum.DELETE_FAILED
        }

    async def test_restart_during_deletion_is_resumed(self, service, servers_repository, loader):
        server = make_server_entity(state=ServerStateEnum.DELETING)
        loader.servers_service.delete.side_effect = CancelledError()

        with pytest.raises(CancelledError):
            await service._delete_server(server=server)

        # The row is still DELETING, so the next start finds it.
        servers_repository.update_one.assert_not_awaited()
        servers_repository.delete_one.assert_not_awaited()

        loader.servers_service.delete.side_effect = None
        servers_repository.get_many_by_state.return_value = [server]

        await service.resume_deletions()

        servers_repository.get_many_by_state.assert_awaited_once_with(state=ServerStateEnum.DELETING)
        enqueued = service.deletion_queue.enqueue.await_args
        await enqueued.args[0](**enqueued.kwargs)
        servers_repository.delete_one.assert_awaited_once_with(server_id=1)


class TestRunServerTask:
    async def _run(self, service, operation):
        await service._run_server_task(operation=operation, server_id=1, version="1.0.0", download_link=None)

    async def test_task_that_ends_without_a_state_fails_the_server(
        self, service, servers_repository, connections_manager
    ):
        servers_repository.update_many_states.side_effect = [[1], []]
        operation = AsyncMock()

        await self._run(service, operation)

        operation.assert_awaited_once_with(server_id=1, version="1.0.0", download_link=None)
        assert servers_repository.update_many_states.await_args_list[0].kwargs["server_ids"] == Batch([1])
        message = connections_manager.send_to_room.await_args.kwargs["data"]
        assert message["data"] == {"server_id": 1, "state": ServerStateEnum.INSTALL_FAILED}

    async def test_error_fails_the_server_and_is_raised(self, service, servers_repository):
        servers_repository.update_many_states.side_effect = [[], [1]]

        with pytest.raises(ValueError):
            await self._run(service, AsyncMock(side_effect=ValueError("bad version")))

        assert servers_repository.update_many_states.await_count == 2

    async def test_canceled_task_keeps_the_state(self, service, servers_repository):
        with pytest.raises(CancelledError):
            await self._run(service, AsyncMock(side_effect=CancelledError()))

        servers_repository.update_many_states.assert_not_awaited()

    async def test_finished_server_is_not_changed(self, service, servers_repository, connections_manager):
        servers_repository.update_many_states.side_effect = [[], []]

        await self._run(service, AsyncMock())

        connections_manager.send_to_room.assert_not_awaited()


class TestGetStates:
    async def test_reads_the_database(self, service, servers_repository):
        servers_repository.get_states.return_value = {1: ServerStateEnum.INSTALLED}

        assert await service.get_states() == {1: ServerStateEnum.INSTALLED}


class TestCancel:
    @pytest.mark.parametrize(
        ("state", "canceled"),
        [
            (ServerStateEnum.PENDING, ServerStateEnum.INSTALL_CANCELED),
            (ServerStateEnum.INSTALLATION, ServerStateEnum.INSTALL_CANCELED),
            (ServerStateEnum.UPGRADING, ServerStateEnum.UPGRADE_CANCELED)
        ]
    )
    async def test_cancels_running_operation(self, service, servers_repository, loader, queue, state, canceled):
        servers_repository.get_one_by_id.return_value = make_server_entity(state=state)
        order = []
        queue.cancel.side_effect = lambda task_key: order.append(("queue", task_key))
        loader.servers_service.cancel.side_effect = lambda server_id, state: order.append(("game", state))

        await service.cancel_one(1)

        queue.cancel.assert_awaited_once_with(task_key="servers:1")
        loader.servers_service.cancel.assert_awaited_once_with(server_id=1, state=canceled)
        # The running task is stopped before the game module cleans up after it.
        assert order == [("queue", "servers:1"), ("game", canceled)]

    async def test_server_that_became_ready_is_kept(self, service, servers_repository, loader):
        servers_repository.get_one_by_id.side_effect = [
            make_server_entity(state=ServerStateEnum.INSTALLATION),
            make_server_entity(state=ServerStateEnum.INSTALLED)
        ]

        with pytest.raises(ConflictError):
            await service.cancel_one(1)

        loader.servers_service.cancel.assert_not_awaited()

    async def test_nothing_to_cancel(self, service, servers_repository, loader, queue):
        servers_repository.get_one_by_id.return_value = make_server_entity(state=ServerStateEnum.INSTALLED)

        with pytest.raises(ConflictError):
            await service.cancel_one(1)

        queue.cancel.assert_not_awaited()
        loader.servers_service.cancel.assert_not_awaited()


class TestContainerControl:
    @pytest.fixture(autouse=True)
    def existing_server(self, servers_repository):
        servers_repository.get_one_by_id.return_value = make_server_entity()

    @pytest.mark.parametrize(
        ("method", "client_method"),
        [("start", "container_start"), ("stop", "container_stop"), ("restart", "container_restart")]
    )
    async def test_lifecycle_targets_runtime_container(self, service, containers_client, method, client_method):
        await getattr(service, method)(1)

        getattr(containers_client, client_method).assert_awaited_once_with(container_name=RUNTIME)

    async def test_unknown_game_module(self, service, servers_repository, containers_client):
        servers_repository.get_one_by_id.return_value = make_server_entity(game_name="terraria")

        with pytest.raises(NotFoundError):
            await service.start(1)

        containers_client.container_start.assert_not_awaited()

    @pytest.mark.parametrize("state", [
        state for state in ServerStateEnum
        if state not in (
            ServerStateEnum.INSTALLED, ServerStateEnum.UPGRADE_FAILED, ServerStateEnum.UPGRADE_CANCELED
        )
    ])
    async def test_busy_or_not_installed_server_is_not_controlled(
        self, service, servers_repository, containers_client, state
    ):
        servers_repository.get_one_by_id.return_value = make_server_entity(state=state)

        for control in (service.start, service.stop, service.restart):
            with pytest.raises(ConflictError):
                await control(1)

        with pytest.raises(ConflictError):
            await service.execute(1, ServerExecuteDto(command="say hello"))

        assert containers_client.mock_calls == []

    @pytest.mark.parametrize("state", [ServerStateEnum.UPGRADE_FAILED, ServerStateEnum.UPGRADE_CANCELED])
    async def test_server_is_controlled_after_unfinished_upgrade(
        self, service, servers_repository, containers_client, state
    ):
        servers_repository.get_one_by_id.return_value = make_server_entity(state=state)

        await service.start(1)

        containers_client.container_start.assert_awaited_once_with(container_name=RUNTIME)

    async def test_command_to_stopped_server_conflicts(self, service, containers_client):
        containers_client.container_execute.side_effect = ConflictError("Container is not running")

        with pytest.raises(ConflictError, match="Server"):
            await service.execute(1, ServerExecuteDto(command="say hello"))

    async def test_status(self, service, containers_client):
        containers_client.container_status.return_value = ContainerStatus(running=True, port=25565)

        result = await service.status(1)

        assert (result.running, result.port) == (True, 25565)

    async def test_execute_passes_command_as_separate_argument(self, service, containers_client):
        await service.execute(1, ServerExecuteDto(command="say hello"))

        containers_client.container_execute.assert_awaited_once_with(
            container_name=RUNTIME,
            command=[
                "sh",
                "-c",
                f'printf "%s\\n" "$1" > {ContainerConstants.SERVER_FIFO}',
                "cobalt_execute",
                "say hello"
            ]
        )

    async def test_execute_script_never_contains_user_input(self, service, containers_client):
        payload = 'say "$(id)"; `id`'

        await service.execute(1, ServerExecuteDto(command=payload))

        script = containers_client.container_execute.await_args.kwargs["command"][2]
        assert payload not in script
        assert "$(" not in script and "`" not in script

    @pytest.mark.skipif(which("sh") is None, reason="requires a POSIX shell")
    @pytest.mark.parametrize(
        "payload",
        [
            'say hi"; touch {marker}; echo "',
            "say hi'; touch {marker}; echo '",
            "say $(touch {marker})",
            "say `touch {marker}`",
            "say hi && touch {marker}",
            "say hi | touch {marker}",
            'say \\"; touch {marker}; echo \\"',
            "say %s %d %n {marker}",
            "-n say hi"
        ]
    )
    async def test_execute_does_not_allow_shell_injection(
        self, service, containers_client, monkeypatch, tmp_path, payload
    ):
        # Run the exact argv the service builds through a real shell, with the FIFO
        # replaced by a regular file, and check the payload is written verbatim.
        fifo = tmp_path / "fifo"
        marker = tmp_path / "pwned"
        monkeypatch.setattr(ContainerConstants, "SERVER_FIFO", str(fifo))
        payload = payload.format(marker=marker)

        await service.execute(1, ServerExecuteDto(command=payload))
        argv = containers_client.container_execute.await_args.kwargs["command"]
        run(argv, check=True, timeout=5)

        assert not marker.exists()
        assert fifo.read_text() == payload + "\n"

    @pytest.mark.parametrize("payload", ["say hi\nop attacker", "say hi\rstop", "say\x00hi", "say\x1bhi", "say\x7f"])
    async def test_execute_rejects_control_characters(self, service, containers_client, servers_repository, payload):
        with pytest.raises(ValidationError):
            await service.execute(1, ServerExecuteDto(command=payload))

        servers_repository.get_one_by_id.assert_not_awaited()
        containers_client.container_execute.assert_not_awaited()

    async def test_execute_allows_unicode_text(self, service, containers_client):
        await service.execute(1, ServerExecuteDto(command="say Привіт, світе! ✓"))

        assert containers_client.container_execute.await_args.kwargs["command"][-1] == "say Привіт, світе! ✓"


class TestStatesSubscription:
    async def test_subscribe_and_unsubscribe(self, service, connections_manager):
        await service.subscribe_states(5)
        await service.unsubscribe_states(5)

        connections_manager.join_room.assert_awaited_once_with(connection_id=5, room_name="servers:states")
        connections_manager.leave_room.assert_awaited_once_with(connection_id=5, room_name="servers:states")
