#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
from typing import List

from domain.enums import EnvironmentEnum
from application.contracts.games import AbstractGameModule
from composition import ApplicationContainer
from games.minecraft.fabric.application.services import FabricServersService
from games.minecraft.forge.application.services import ForgeServersService
from games.minecraft.paper.application.services import PaperServersService
from games.minecraft.fabric.infrastructure import FabricLoader
from games.minecraft.forge.infrastructure import ForgeLoader
from games.minecraft.paper.infrastructure import PaperLoader


class MinecraftGameModule(AbstractGameModule):
    """
    Minecraft with its loaders.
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
            name="minecraft",
            has_logs_timestamp=True,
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
        fabric_build_dir = self.game_module_root_dir / "fabric" / "build"
        forge_build_dir = self.game_module_root_dir / "forge" / "build"
        paper_build_dir = self.game_module_root_dir / "paper" / "build"

        fabric_servers_service = FabricServersService(
            build_dir=fabric_build_dir,
            app_containers_dir=self.app_containers_dir,
            host_containers_dir=self.host_containers_dir,
            core_servers_service=self.container.services.servers,
            containers_client=self.container.clients.containers,
            connections_manager=self.container.managers.connections,
            logger=self.container.logger,
            app_environment=self.app_environment
        )

        forge_servers_service = ForgeServersService(
            build_dir=forge_build_dir,
            app_containers_dir=self.app_containers_dir,
            host_containers_dir=self.host_containers_dir,
            core_servers_service=self.container.services.servers,
            containers_client=self.container.clients.containers,
            connections_manager=self.container.managers.connections,
            logger=self.container.logger,
            app_environment=self.app_environment
        )

        paper_servers_service = PaperServersService(
            build_dir=paper_build_dir,
            app_containers_dir=self.app_containers_dir,
            host_containers_dir=self.host_containers_dir,
            core_servers_service=self.container.services.servers,
            containers_client=self.container.clients.containers,
            connections_manager=self.container.managers.connections,
            logger=self.container.logger,
            app_environment=self.app_environment
        )

        return [
            FabricLoader(
                game_id=self.game_id,
                name="fabric",
                servers_service=fabric_servers_service,
                http_client=self.container.clients.http,
                logger=self.container.logger
            ),
            ForgeLoader(
                game_id=self.game_id,
                name="forge",
                servers_service=forge_servers_service,
                http_client=self.container.clients.http,
                logger=self.container.logger
            ),
            PaperLoader(
                game_id=self.game_id,
                name="paper",
                servers_service=paper_servers_service,
                http_client=self.container.clients.http,
                logger=self.container.logger
            )
        ]
