#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Optional

from application.contracts.games import AbstractServersService
from games.minecraft.shared import get_java_version


class FabricServersService(AbstractServersService):
    """
    Minecraft Fabric servers service. It describes the image, ports and variables, the containers are managed by
    :class:`AbstractServersService`.
    """
    _INTERNAL_PORT = 25565
    _INSTALLATION_MARKER = "fabric-server.jar"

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
        java_version = get_java_version(version)

        try:
            port = await self.reserve_ports(
                server_id=server_id,
                count=1
            )

            await self._create_installer_container(
                server_id=server_id,
                installation_marker=self._INSTALLATION_MARKER,
                image_build_args={
                    "FABRIC_LINK": download_link
                }
            )

            await self._create_runtime_container(
                server_id=server_id,
                ports={
                    f"{self._INTERNAL_PORT}/tcp": port
                },
                image_build_args={
                    "JAVA_VERSION": java_version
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
        ...