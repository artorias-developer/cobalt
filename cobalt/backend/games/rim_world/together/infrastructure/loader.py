#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from application.contracts.games import (
    AbstractLoader,
    AbstractServersService
)
from application.contracts.clients import AbstractRepositoriesClient
from application.contracts.loggers import AbstractLogger


class TogetherLoader(AbstractLoader):
    """
    RimWorld Together loader: its versions and download links.
    """
    GITHUB_REPOSITORY = "RimWorld-Together/Rimworld-Together"
    DOWNLOAD_LINK = "https://github.com/RimWorld-Together/Rimworld-Together/releases/download/{version}/linux-x64.zip"

    github_client: AbstractRepositoriesClient
    logger: AbstractLogger

    def __init__(
        self,
        game_id: int,
        name: str,
        servers_service: AbstractServersService,
        github_client: AbstractRepositoriesClient,
        logger: AbstractLogger
    ):
        AbstractLoader.__init__(
            self,
            game_id=game_id,
            name=name,
            servers_service=servers_service
        )

        self.github_client = github_client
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
        unsupported_versions = self.get_unsupported_versions()
        default_versions = self.get_default_versions()

        all_versions = await self.github_client.get_all_versions(
            repository=self.GITHUB_REPOSITORY,
            stop_on_version=default_versions[0]
        )

        versions = [
            version
            for version in all_versions
            if version not in unsupported_versions
        ]

        if not versions:
            return default_versions

        return versions + default_versions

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
        """
        return self.DOWNLOAD_LINK.format(
            version=version
        )

    def get_unsupported_versions(self) -> List[str]:
        """
        Lists the versions the source offers but that do not work with the images of the dashboard.

        Parameters:
        - None.

        Returns:
        - List: Versions to leave out.
        """
        return [
            "24.9.1.1.Patcher.Fix",
            "1.5.0",
            "1.4.0",
            "1.3.2",
            "1.3.1",
            "1.3.0",
            "1.2.0"
        ]

    def get_default_versions(self) -> List[str]:
        """
        Gets the versions used while the source cannot be reached, for example on the first start without internet.

        Parameters:
        - None.

        Returns:
        - List: Versions, the newest first.
        """
        return [
            "26.8.31.1",
            "26.8.16.1_(1)",
            "26.8.16.1",
            "26.8.9.1",
            "26.7.25.1",
            "26.6.23.1",
            "26.6.9.1",
            "26.6.8.1",
            "26.5.24.1",
            "26.4.18.1",
            "26.4.1.1",
            "26.3.30.1",
            "26.3.28.1",
            "26.3.27.1",
            "26.3.23.1",
            "26.3.6.1",
            "26.2.13.1",
            "26.1.18.1",
            "26.1.3.1",
            "25.12.19.1",
            "25.12.16.1",
            "25.12.14.1",
            "25.12.13.1",
            "25.7.11.1",
            "25.6.28.1",
            "25.5.9.1",
            "25.3.9.1",
            "25.1.31.1",
            "25.1.2.1",
            "24.11.5.1",
            "24.11.2.1",
            "24.10.6.1",
            "24.9.1.1",
            "24.8.31.1",
            "24.7.19.1",
            "24.6.28.1",
            "24.6.23.1",
            "24.6.8.1",
            "24.6.7.1"
        ]
