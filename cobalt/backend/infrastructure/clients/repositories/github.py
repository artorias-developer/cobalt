#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List, Optional

from application.contracts.clients import (
    AbstractHttpClient,
    AbstractRepositoriesClient
)
from application.contracts.loggers import AbstractLogger


class GithubClient(AbstractRepositoriesClient):
    """
    Reads the releases of a repository from the GitHub API.
    """
    _GITHUB_API_URL = "https://api.github.com/repos/{repository}"

    http_client: AbstractHttpClient

    def __init__(
        self,
        http_client: AbstractHttpClient,
        logger: AbstractLogger
    ):
        self.http_client = http_client
        self.logger = logger

    async def initialize(self) -> None:
        """
        Open the underlying HTTP client session and prepare the client for use. Should be called on application startup
        if the client isn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.http_client.initialize()

    async def close(self) -> None:
        """
        Close the underlying HTTP client session and free its connections. Should be called on application shutdown if
        the client wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        await self.http_client.close()

    async def get_all_versions(
        self,
        repository: str,
        pre_release: bool = False,
        per_page: int = 100,
        stop_on_version: Optional[str] = None
    ) -> List[str]:
        """
        Gets all release versions from a GitHub repository.

        Parameters:
        - repository: Repository URL.
        - pre_release: Whether to include prerelease versions.
        - per_page: Number of releases to fetch per page.
        - stop_on_version: Stop fetching once this version tag is reached.

        Returns:
        - List: List of versions.
        """
        url = self._GITHUB_API_URL.format(
            repository=repository
        )

        versions = []
        page = 1
        found_stop_version = False

        try:
            while True:
                response = await self.http_client.request(
                    url=f"{url}/releases",
                    method="GET",
                    params={"per_page": per_page, "page": page},
                )

                if not response or not isinstance(response, list):
                    break

                for release in response:
                    tag_name = release.get("tag_name")

                    if not tag_name:
                        continue

                    if not pre_release and release.get("prerelease", False):
                        continue

                    if tag_name == stop_on_version:
                        found_stop_version = True
                        break

                    versions.append(tag_name)

                if found_stop_version:
                    break

                if len(response) < per_page:
                    break

                page += 1

        except Exception:
            self.logger.exception(f'Error while getting "{repository}" release versions:')

        return versions