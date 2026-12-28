#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Setup of the loaders of a game module.
"""

from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from domain.exceptions import NotFoundError, UnexpectedError
from application.contracts.games import AbstractGameModule

from helpers.factories import make_loader_dto


@pytest.fixture
def loader() -> SimpleNamespace:
    return SimpleNamespace(
        name="vanilla",
        game_id=1,
        get_versions=AsyncMock(return_value=["1.2.0", "1.1.0", "1.0.0"]),
        get_unsupported_versions=lambda: ["0.1.0"]
    )


@pytest.fixture
def game_module(loader, loaders_service_mock, logger) -> AbstractGameModule:
    class _GameModule(AbstractGameModule):
        def get_loaders(self):
            return [loader]

    module = _GameModule(
        name="minecraft",
        has_logs_timestamp=False,
        app_containers_dir=Path("/app/containers"),
        host_containers_dir=Path("/host/containers"),
        container=MagicMock(services=SimpleNamespace(loaders=loaders_service_mock), logger=logger)
    )
    module.game_id = 1

    return module


def _outdated_loader():
    return make_loader_dto().model_copy(update={"updated_at": datetime(2020, 1, 1, tzinfo=timezone.utc)})


class TestSetupLoaders:
    async def test_existing_loader_is_updated_and_registered(self, game_module, loader, loaders_service_mock):
        loaders_service_mock.get_one_by_name.return_value = _outdated_loader()

        await game_module.setup_loaders()

        assert loaders_service_mock.update_one.await_args.kwargs["dto"].versions == ["1.2.0", "1.1.0", "1.0.0"]
        assert game_module.loaders == {"vanilla": loader}

    @pytest.mark.parametrize(
        ("known", "received", "expected"),
        [
            (["1.1.0", "1.0.0", "0.9.0", "0.8.0"], ["1.2.0", "1.1.0"], ["1.2.0", "1.1.0", "1.0.0", "0.9.0", "0.8.0"]),
            (["1.1.0", "1.0.0", "0.9.0"], ["1.0.0"], ["1.1.0", "1.0.0", "0.9.0"]),
            (["1.0.0", "0.1.0"], ["1.1.0", "1.0.0"], ["1.1.0", "1.0.0"])
        ],
        ids=["source removed versions", "source is not available", "unsupported version"]
    )
    async def test_new_versions_are_added_to_the_known_ones(
        self, game_module, loader, loaders_service_mock, known, received, expected
    ):
        loaders_service_mock.get_one_by_name.return_value = _outdated_loader().model_copy(update={"versions": known})
        loader.get_versions.return_value = received

        await game_module.setup_loaders()

        assert loaders_service_mock.update_one.await_args.kwargs["dto"].versions == expected

    async def test_failed_update_keeps_loader_registered(self, game_module, loader, loaders_service_mock, logger):
        loaders_service_mock.get_one_by_name.return_value = _outdated_loader()
        loaders_service_mock.update_one.side_effect = UnexpectedError("database is down")

        await game_module.setup_loaders()

        assert game_module.loaders == {"vanilla": loader}
        logger.exception.assert_called_once()

    async def test_missing_loader_is_created_and_registered(self, game_module, loader, loaders_service_mock):
        loaders_service_mock.get_one_by_name.side_effect = NotFoundError("Loader not found")
        loaders_service_mock.create_one.return_value = make_loader_dto()

        await game_module.setup_loaders()

        loaders_service_mock.update_one.assert_not_awaited()
        assert game_module.loaders == {"vanilla": loader}

    async def test_loader_that_cannot_be_created_is_skipped(self, game_module, loaders_service_mock, logger):
        loaders_service_mock.get_one_by_name.side_effect = NotFoundError("Loader not found")
        loaders_service_mock.create_one.side_effect = UnexpectedError("database is down")

        await game_module.setup_loaders()

        assert game_module.loaders == {}
        logger.exception.assert_called_once()

    async def test_version_that_cannot_be_stored_is_left_out(self, game_module, loader, loaders_service_mock, logger):
        loaders_service_mock.get_one_by_name.return_value = _outdated_loader()
        loader.get_versions.return_value = ["2.0.0-prerelease-20261228", "1.2.0"]

        await game_module.setup_loaders()

        versions = loaders_service_mock.update_one.await_args.kwargs["dto"].versions
        assert "1.2.0" in versions
        assert "2.0.0-prerelease-20261228" not in versions
        logger.warning.assert_called_once()

    async def test_loader_that_cannot_be_read_is_skipped(self, game_module, loaders_service_mock, logger):
        loaders_service_mock.get_one_by_name.side_effect = UnexpectedError("database is down")

        await game_module.setup_loaders()

        assert game_module.loaders == {}
        logger.exception.assert_called_once()
