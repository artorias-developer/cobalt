#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import Event, create_task, wait_for
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import WebSocketDisconnect

from application.managers.connections.shared import ConnectionConstants
from presentation.ws.fastapi.v1.managers import ConnectionsManager


@pytest.fixture
def manager(logger) -> ConnectionsManager:
    return ConnectionsManager(logger=logger)


def make_socket() -> MagicMock:
    socket = MagicMock()
    socket.send_json = AsyncMock()
    socket.send_text = AsyncMock()
    socket.close = AsyncMock()
    return socket


class TestHasConnections:
    async def test_unknown_room_has_no_connections(self, manager):
        assert await manager.has_connections(room_name="logs:host") is False

    async def test_room_with_connection(self, manager):
        await manager.register(connection_id=1, connection=make_socket())
        await manager.join_room(connection_id=1, room_name="logs:host")

        assert await manager.has_connections(room_name="logs:host") is True

    async def test_room_is_empty_after_last_leave(self, manager):
        await manager.register(connection_id=1, connection=make_socket())
        await manager.join_room(connection_id=1, room_name="logs:host")
        await manager.leave_room(connection_id=1, room_name="logs:host")

        assert await manager.has_connections(room_name="logs:host") is False

    async def test_room_is_empty_after_unregister(self, manager):
        await manager.register(connection_id=1, connection=make_socket())
        await manager.join_room(connection_id=1, room_name="logs:host")
        await manager.unregister(connection_id=1)

        assert await manager.has_connections(room_name="logs:host") is False


class TestSendToRoom:
    async def test_message_is_serialized_once_and_sent_to_every_connection(self, manager):
        sockets = {connection_id: make_socket() for connection_id in (1, 2)}

        for connection_id, socket in sockets.items():
            await manager.register(connection_id=connection_id, connection=socket)
            await manager.join_room(connection_id=connection_id, room_name="logs:host")

        await manager.send_to_room(room_name="logs:host", data={"type": "message", "data": ["ü"]})

        for socket in sockets.values():
            socket.send_text.assert_awaited_once_with('{"type":"message","data":["ü"]}')

    async def test_slow_connection_does_not_delay_others(self, manager):
        release = Event()
        fast_received = Event()

        async def slow_send(text):
            await release.wait()

        async def fast_send(text):
            fast_received.set()

        slow = make_socket()
        slow.send_text.side_effect = slow_send
        fast = make_socket()
        fast.send_text.side_effect = fast_send

        for connection_id, socket in ((1, slow), (2, fast)):
            await manager.register(connection_id=connection_id, connection=socket)
            await manager.join_room(connection_id=connection_id, room_name="logs:host")

        sending = create_task(manager.send_to_room(room_name="logs:host", data={"type": "message"}))

        await wait_for(fast_received.wait(), timeout=1)
        assert not sending.done()

        release.set()
        await wait_for(sending, timeout=1)

    async def test_disconnected_connection_is_unregistered(self, manager, logger):
        gone = make_socket()
        gone.send_text.side_effect = WebSocketDisconnect()
        broken = make_socket()
        broken.send_text.side_effect = RuntimeError("boom")

        for connection_id, socket in ((1, gone), (2, broken)):
            await manager.register(connection_id=connection_id, connection=socket)
            await manager.join_room(connection_id=connection_id, room_name="logs:host")

        await manager.send_to_room(room_name="logs:host", data={"type": "message"})

        assert 1 not in await manager.get_connections()
        assert 2 in await manager.get_connections()
        logger.error.assert_called_once()

    async def test_hung_connection_is_closed_and_others_get_the_message(self, manager, monkeypatch):
        monkeypatch.setattr(ConnectionsManager, "_SEND_TIMEOUT_SECONDS", 0.05)

        async def hang(text):
            await Event().wait()

        hung = make_socket()
        hung.send_text.side_effect = hang
        healthy = make_socket()

        for connection_id, socket in ((1, hung), (2, healthy)):
            await manager.register(connection_id=connection_id, connection=socket)
            await manager.join_room(connection_id=connection_id, room_name="logs:host")

        await wait_for(manager.send_to_room(room_name="logs:host", data={"type": "message"}), timeout=2)

        assert set(await manager.get_connections()) == {2}
        hung.close.assert_awaited_once()
        healthy.send_text.assert_awaited_once()

    async def test_empty_room_sends_nothing(self, manager):
        socket = make_socket()
        await manager.register(connection_id=1, connection=socket)

        await manager.send_to_room(room_name="logs:host", data={"type": "message"})

        socket.send_text.assert_not_awaited()


class TestFindRooms:
    async def test_returns_copies_of_matching_rooms(self, manager):
        await manager.register(connection_id=1, connection=make_socket())
        await manager.join_room(connection_id=1, room_name="cpu:1", metadata={"type": "cpu", "server_id": 1})
        await manager.join_room(connection_id=1, room_name="ram:1", metadata={"type": "ram", "server_id": 1})

        rooms = await manager.find_rooms_by_metadata(type="cpu")

        assert [room_name for room_name, _ in rooms] == ["cpu:1"]

        rooms[0][1].connections.clear()

        assert await manager.has_connections(room_name="cpu:1") is True


class TestReconnectUser:
    async def test_closes_every_connection_of_user_only(self, manager):
        sockets = {connection_id: make_socket() for connection_id in (1, 2, 3)}

        for connection_id, user_id in ((1, 7), (2, 7), (3, 8)):
            sockets[connection_id].state.user.id = user_id
            await manager.register(connection_id=connection_id, connection=sockets[connection_id])

        await manager.reconnect_user(user_id=7)

        assert set(await manager.get_connections()) == {3}
        assert sockets[1].close.await_args.kwargs["code"] == ConnectionConstants.RECONNECT_CLOSE_CODE
        sockets[2].close.assert_awaited_once()
        sockets[3].close.assert_not_awaited()
