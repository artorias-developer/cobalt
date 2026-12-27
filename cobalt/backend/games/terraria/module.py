#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
from typing import List

from domain.enums import EnvironmentEnum
from application.contracts.games import AbstractGameModule
from composition import ApplicationContainer
from games.terraria.vanilla.application.services import VanillaServersService
from games.terraria.tmodloader.application.services import TModLoaderServersService
from games.terraria.vanilla.infrastructure import VanillaLoader
from games.terraria.tmodloader.infrastructure import TModLoaderLoader


class TerrariaGameModule(AbstractGameModule):
    """
    Terraria with its loaders.
    """
    app_environment: EnvironmentEnum
    game_module_root_dir: Path

    def __init__(
        self,
        app_environment: EnvironmentEnum,
        app_containers_dir: Path,
        host_containers_dir: Path,
        container: ApplicationContainer
    ):
        super().__init__(
            name="terraria",
            has_logs_timestamp=False,
            app_containers_dir=app_containers_dir,
            host_containers_dir=host_containers_dir,
            container=container
        )

        self.app_environment = app_environment
        self.game_module_root_dir = Path(__file__).parents[0]

    def get_loaders(self) -> List:
        """
        Creates the loaders of the game. :meth:`AbstractGameModule.setup_loaders` registers them.

        Parameters:
        - None.

        Returns:
        - List: Loaders of the game.
        """
        vanilla_build_dir = self.game_module_root_dir / "vanilla" / "build"
        tmodloader_build_dir = self.game_module_root_dir / "tmodloader" / "build"

        vanilla_servers_service = VanillaServersService(
            build_dir=vanilla_build_dir,
            app_containers_dir=self.app_containers_dir,
            host_containers_dir=self.host_containers_dir,
            core_servers_service=self.container.services.servers,
            containers_client=self.container.clients.containers,
            connections_manager=self.container.managers.connections,
            logger=self.container.logger,
            app_environment=self.app_environment
        )

        tmodloader_servers_service = TModLoaderServersService(
            build_dir=tmodloader_build_dir,
            app_containers_dir=self.app_containers_dir,
            host_containers_dir=self.host_containers_dir,
            core_servers_service=self.container.services.servers,
            containers_client=self.container.clients.containers,
            connections_manager=self.container.managers.connections,
            logger=self.container.logger,
            app_environment=self.app_environment
        )

        return [
            VanillaLoader(
                game_id=self.game_id,
                name="vanilla",
                servers_service=vanilla_servers_service,
                http_client=self.container.clients.http,
                logger=self.container.logger
            ),
            TModLoaderLoader(
                game_id=self.game_id,
                name="tmodloader",
                servers_service=tmodloader_servers_service,
                github_client=self.container.clients.github,
                logger=self.container.logger
            )
        ]
