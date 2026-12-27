#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from .services import AbstractServersService


class AbstractLoader(ABC):
    """
    Way to run a game, for example vanilla or a mod loader. It knows the versions and their download links, its servers
    are created by :class:`AbstractServersService`.
    """
    game_id: int
    name: str
    servers_service: AbstractServersService

    def __init__(
        self,
        game_id: int,
        name: str,
        servers_service: AbstractServersService
    ):
        self.game_id = game_id
        self.name = name
        self.servers_service = servers_service

    @abstractmethod
    async def get_versions(self) -> List[str]:
        """
        Gets the versions that can be installed, the newest first. Unsupported ones are left out, see
        :meth:`get_unsupported_versions`.

        Parameters:
        - None.

        Returns:
        - List: Versions, the newest first.
        """
        ...

    @abstractmethod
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
        ...

    @staticmethod
    def get_unsupported_versions() -> List[str]:
        """
        Lists the versions the source offers but that do not work with the images of the dashboard.

        Parameters:
        - None.

        Returns:
        - List: Versions to leave out.
        """
        ...

    @abstractmethod
    def get_default_versions(self) -> List[str]:
        """
        Gets the versions used while the source cannot be reached, for example on the first start without internet.

        Parameters:
        - None.

        Returns:
        - List: Versions, the newest first.
        """
        ...
