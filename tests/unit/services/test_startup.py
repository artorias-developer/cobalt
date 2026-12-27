#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Startup of the game modules: the games keep their order, slow loaders do not wait for each other.
"""

from asyncio import Barrier, sleep, wait_for
from types import SimpleNamespace
from unittest.mock import MagicMock

import main
from main import CobaltApplication


async def test_games_keep_order_and_loaders_are_set_up_concurrently(tmp_path, monkeypatch):
    created = []
    barrier = Barrier(2)

    def make_module(name, delay):
        class _Module:
            def __init__(self, **_):
                self.name = name

            async def setup_game(self):
                await sleep(delay)
                created.append(name)

            async def setup_loaders(self):
                assert created == ["slow", "fast"]
                await barrier.wait()

        return _Module

    monkeypatch.setattr(main, "ENABLED_GAME_MODULES", [make_module("slow", 0.01), make_module("fast", 0)])

    application = CobaltApplication()
    application.container = MagicMock()
    application.config = SimpleNamespace(
        server=SimpleNamespace(app_containers_dir=tmp_path, host_containers_dir=tmp_path, environment="dev")
    )

    await wait_for(application._initialize_game_modules(), timeout=2)

    assert list(application.game_modules) == ["slow", "fast"]
