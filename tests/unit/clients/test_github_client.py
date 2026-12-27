#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Any, Dict
from unittest.mock import AsyncMock, create_autospec

import pytest

from application.contracts.clients import AbstractHttpClient
from application.contracts.loggers import AbstractLogger
from infrastructure.clients.repositories.github import GithubClient


def make_release(tag_name: str, prerelease: bool = False) -> Dict[str, Any]:
    return {"tag_name": tag_name, "prerelease": prerelease}


@pytest.fixture
def http_client() -> AsyncMock:
    return create_autospec(AbstractHttpClient, instance=True)


@pytest.fixture
def logger() -> AsyncMock:
    return create_autospec(AbstractLogger, instance=True)


@pytest.fixture
def client(http_client, logger) -> GithubClient:
    return GithubClient(http_client=http_client, logger=logger)


class TestGetAllVersions:
    async def test_reads_pages_until_a_short_one(self, client, http_client):
        http_client.request.side_effect = [
            [make_release("v3"), make_release("v2")],
            [make_release("v1")]
        ]

        versions = await client.get_all_versions(repository="owner/game", per_page=2)

        assert versions == ["v3", "v2", "v1"]
        assert [call.kwargs["params"]["page"] for call in http_client.request.await_args_list] == [1, 2]
        assert http_client.request.await_args.kwargs["url"] == "https://api.github.com/repos/owner/game/releases"

    async def test_stops_on_an_empty_page(self, client, http_client):
        http_client.request.side_effect = [[make_release("v2"), make_release("v1")], []]

        assert await client.get_all_versions(repository="owner/game", per_page=2) == ["v2", "v1"]

    async def test_skips_prereleases_and_releases_without_tag(self, client, http_client):
        http_client.request.return_value = [make_release("v2-beta", prerelease=True), {"name": "draft"}, make_release("v1")]

        assert await client.get_all_versions(repository="owner/game") == ["v1"]

    async def test_prereleases_can_be_included(self, client, http_client):
        http_client.request.return_value = [make_release("v2-beta", prerelease=True), make_release("v1")]

        assert await client.get_all_versions(repository="owner/game", pre_release=True) == ["v2-beta", "v1"]

    async def test_stops_before_the_given_version(self, client, http_client):
        http_client.request.return_value = [make_release("v3"), make_release("v2"), make_release("v1")]

        versions = await client.get_all_versions(repository="owner/game", per_page=3, stop_on_version="v2")

        assert versions == ["v3"]
        http_client.request.assert_awaited_once()

    async def test_unexpected_answer_gives_no_versions(self, client, http_client):
        http_client.request.return_value = {"message": "API rate limit exceeded"}

        assert await client.get_all_versions(repository="owner/game") == []

    async def test_error_is_logged_and_loaded_versions_are_kept(self, client, http_client, logger):
        http_client.request.side_effect = [[make_release("v2")], RuntimeError("connection lost")]

        assert await client.get_all_versions(repository="owner/game", per_page=1) == ["v2"]
        logger.exception.assert_called_once()


class TestLifecycle:
    async def test_opens_and_closes_the_http_client(self, client, http_client):
        await client.initialize()
        await client.close()

        http_client.initialize.assert_awaited_once()
        http_client.close.assert_awaited_once()
