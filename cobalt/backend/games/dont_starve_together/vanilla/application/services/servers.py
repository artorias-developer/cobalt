#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Optional

from application.contracts.games import AbstractServersService
from application.clients.containers.shared import ContainerConstants


class VanillaServersService(AbstractServersService):
    """
    Don't Starve Together Vanilla servers service. It describes the image, ports and variables, the containers are
    managed by :class:`AbstractServersService`.
    """
    is_upgrade_supported = True

    _INTERNAL_PORT = 10999
    _STEAM_APP_ID = 343050
    _INSTALLATION_MARKER = "bin/dontstarve_dedicated_server_nullrenderer"

    async def create(
        self,
        server_id: int,
        version: str,
        download_link: Optional[str]
    ) -> None:
        """
        Installs a server and starts it. It runs in the queue, so an error is not raised but logged, and the server gets
        the state :attr:`ServerStateEnum.INSTALL_FAILED`. The ports are reserved until the runtime container publishes
        them.

        Parameters:
        - server_id: ID of the server.
        - version: Version of the game, one of the versions of the loader.
        - download_link: Address of the server files, see :meth:`AbstractLoader.get_download_link`.

        Returns:
        - None.
        """
        try:
            port = await self.reserve_ports(
                server_id=server_id,
                count=1
            )

            container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
                server_id=server_id
            )

            await self._create_installer_container(
                server_id=server_id,
                is_steam_server=True,
                steam_app_id=self._STEAM_APP_ID,
                installation_marker=self._INSTALLATION_MARKER,
                container_environment={
                    "CONTAINER_NAME": container_name,
                    "CLUSTER_KEY": self.generate_random_key()
                }
            )

            await self._create_runtime_container(
                server_id=server_id,
                is_steam_server=True,
                ports={
                    f"{self._INTERNAL_PORT}/udp": port
                }
            )
        except Exception:
            self.logger.exception(f'Error while creating server {server_id}:')
        finally:
            await self.release_ports(
                server_id=server_id
            )

    async def upgrade(
        self,
        server_id: int,
        version: str,
        download_link: Optional[str]
    ) -> None:
        """
        Installs another version into an existing server. It runs in the queue, so an error is not raised but logged,
        and the server gets the state :attr:`ServerStateEnum.UPGRADE_FAILED`.

        Parameters:
        - server_id: ID of the server.
        - version: Version of the game, one of the versions of the loader.
        - download_link: Address of the server files, see :meth:`AbstractLoader.get_download_link`.

        Returns:
        - None.
        """
        try:
            await self._create_upgrader_container(
                server_id=server_id,
                version=version,
                is_steam_server=True,
                steam_app_id=self._STEAM_APP_ID
            )
        except Exception:
            self.logger.exception(f'Error while upgrading server {server_id}:')
