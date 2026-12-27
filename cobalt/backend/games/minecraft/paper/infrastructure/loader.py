#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List, Optional

from domain.exceptions import UnexpectedError
from application.contracts.games import (
    AbstractLoader,
    AbstractServersService
)
from application.contracts.clients import AbstractHttpClient
from application.contracts.loggers import AbstractLogger


class PaperLoader(AbstractLoader):
    """
    Minecraft Paper loader: its versions and download links.
    """
    PAPER_API: str = "https://fill.papermc.io/v3"
    USER_AGENT: str = "cobalt (https://github.com/artorias-developer/cobalt)"

    http_client: AbstractHttpClient
    logger: AbstractLogger

    def __init__(
        self,
        game_id: int,
        name: str,
        servers_service: AbstractServersService,
        http_client: AbstractHttpClient,
        logger: AbstractLogger
    ):
        AbstractLoader.__init__(
            self,
            game_id=game_id,
            name=name,
            servers_service=servers_service
        )

        self.http_client = http_client
        self.logger = logger

    async def get_versions(self) -> List[str]:
        """
        Gets the versions that can be installed, the newest first. Unsupported ones are left out, see
        :meth:`get_unsupported_versions`.

        Parameters:
        - None.

        Returns:
        - List: Versions, the newest first.
        """
        try:
            response = await self.http_client.request(
                url=f"{self.PAPER_API}/projects/paper",
                method="GET",
                headers={"User-Agent": self.USER_AGENT}
            )

            if not response or not isinstance(response, dict):
                return self.get_default_versions()

            versions_dict = response.get("versions")

            if not versions_dict or not isinstance(versions_dict, dict):
                return self.get_default_versions()

            unsupported_versions = self.get_unsupported_versions()

            versions = [
                version
                for group in versions_dict.values()
                for version in group
                if version not in unsupported_versions
                and "-" not in version
            ]

            return versions if versions else self.get_default_versions()

        except Exception:
            self.logger.exception(f'Error while getting "{self.name}" versions:')

        return self.get_default_versions()

    async def _fetch_latest_stable_url(
        self,
        version: str
    ) -> Optional[str]:
        """
        Fetches the latest stable build download URL for the given game version.

        Parameters:
        - version: Game version string.

        Returns:
        - str: Download URL or None on failure.
        """
        try:
            response = await self.http_client.request(
                url=f"{self.PAPER_API}/projects/paper/versions/{version}/builds",
                method="GET",
                headers={"User-Agent": self.USER_AGENT}
            )

            if not response or not isinstance(response, list):
                return None

            for build in response:
                if build.get("channel") == "STABLE":
                    url = build.get("downloads", {}).get("server:default", {}).get("url")

                    if url:
                        return url

        except Exception:
            self.logger.exception(f'Error while getting "{self.name}" download URL for version {version}:')

        return None

    async def get_download_link(
        self,
        version: str
    ) -> str:
        """
        Gets the address the installer downloads the game files from.

        Parameters:
        - version: Version of the game, one of the versions of the loader.

        Returns:
        - str: Address of the file.

        Raises:
        - UnexpectedError: If the source of the game files cannot be reached.
        """
        url = await self._fetch_latest_stable_url(version)

        if not url:
            self.logger.error(f'Failed to resolve stable build URL for "{self.name}" version {version}')
            raise UnexpectedError("Could not fetch stable Paper build for version {version}", version=version)

        return url

    def get_unsupported_versions(self) -> List[str]:
        """
        Lists the versions the source offers but that do not work with the images of the dashboard.

        Parameters:
        - None.

        Returns:
        - List: Versions to leave out.
        """
        return []

    def get_default_versions(self) -> List[str]:
        """
        Gets the versions used while the source cannot be reached, for example on the first start without internet.

        Parameters:
        - None.

        Returns:
        - List: Versions, the newest first.
        """
        return [
            "26.2",
            "26.1.2",
            "26.1.1",
            "1.21.11",
            "1.21.10",
            "1.21.9",
            "1.21.8",
            "1.21.7",
            "1.21.6",
            "1.21.5",
            "1.21.4",
            "1.21.3",
            "1.21.1",
            "1.21",
            "1.20.6",
            "1.20.5",
            "1.20.4",
            "1.20.2",
            "1.20.1",
            "1.20",
            "1.19.4",
            "1.19.3",
            "1.19.2",
            "1.19.1",
            "1.19",
            "1.18.2",
            "1.18.1",
            "1.18",
            "1.17.1",
            "1.17",
            "1.16.5",
            "1.16.4",
            "1.16.3",
            "1.16.2",
            "1.16.1",
            "1.15.2",
            "1.15.1",
            "1.15",
            "1.14.4",
            "1.14.3",
            "1.14.2",
            "1.14.1",
            "1.14",
            "1.13.2",
            "1.13.1",
            "1.13",
            "1.12.2",
            "1.12.1",
            "1.12",
            "1.11.2",
            "1.10.2",
            "1.9.4",
            "1.8.8",
            "1.7.10"
        ]