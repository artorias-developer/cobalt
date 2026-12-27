#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from lxml import html

from application.contracts.games import (
    AbstractLoader,
    AbstractServersService
)
from application.contracts.clients import AbstractHttpClient
from application.contracts.loggers import AbstractLogger


class VanillaLoader(AbstractLoader):
    """
    Factorio Vanilla loader: its versions and download links.
    """
    VERSIONS_LINK: str = "https://factorio.com/download/archive/"
    DOWNLOAD_LINK: str = "https://factorio.com/get-download/{version}/headless/linux64"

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
        versions = []

        response = await self.http_client.request(
            url=self.VERSIONS_LINK,
            method="GET",
        )

        if not response:
            return self.get_default_versions()

        try:
            tree = html.fromstring(response)

            elements = tree.xpath(
                "//a[contains(@class, 'version-button-stable')]/text()"
            )

            if not elements:
                return self.get_default_versions()

            unsupported_versions = self.get_unsupported_versions()

            for text in elements:
                version = text.strip()

                if version and version not in unsupported_versions:
                    versions.append(version)

        except Exception:
            self.logger.exception(f'Error while getting "{self.name}" versions:')

        if not versions:
            versions = self.get_default_versions()

        return versions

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
            "1.1.69",
            "1.1.60",
            "1.1.59",
            "1.1.58",
            "1.1.57",
            "0.15.36",
            "0.11.22",
            "0.11.12",
            "0.10.12",
            "0.9.8",
            "0.8.8",
            "0.7.5",
            "0.6.4"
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
            "2.0.77",
            "2.0.76",
            "2.0.73",
            "2.0.72",
            "2.0.69",
            "2.0.66",
            "2.0.60",
            "2.0.55",
            "2.0.47",
            "2.0.43",
            "2.0.42",
            "2.0.41",
            "2.0.39",
            "2.0.32",
            "2.0.30",
            "2.0.28",
            "2.0.23",
            "2.0.21",
            "2.0.20",
            "2.0.15",
            "2.0.14",
            "2.0.13",
            "2.0.12",
            "2.0.11",
            "2.0.10",
            "2.0.9",
            "2.0.8",
            "2.0.7",
            "1.1.110",
            "1.1.109",
            "1.1.107",
            "1.1.104",
            "1.1.101",
            "1.1.100",
            "1.1.94",
            "1.1.91",
            "1.1.87",
            "1.0.0",
            "0.17.79",
            "0.16.51",
            "0.15.40",
            "0.14.23",
            "0.13.20",
            "0.12.35"
        ]