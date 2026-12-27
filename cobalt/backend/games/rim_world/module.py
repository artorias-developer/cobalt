#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
from typing import List

from domain.enums import EnvironmentEnum
from application.contracts.games import AbstractGameModule
from composition import ApplicationContainer
from games.rim_world.together.application.services import TogetherServersService
from games.rim_world.together.infrastructure import TogetherLoader


class RimWorldGameModule(AbstractGameModule):
    """
    RimWorld with its loaders.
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
            name="rim_world",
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
        together_build_dir = self.game_module_root_dir / "together" / "build"

        together_servers_service = TogetherServersService(
            build_dir=together_build_dir,
            app_containers_dir=self.app_containers_dir,
            host_containers_dir=self.host_containers_dir,
            core_servers_service=self.container.services.servers,
            containers_client=self.container.clients.containers,
            connections_manager=self.container.managers.connections,
            logger=self.container.logger,
            app_environment=self.app_environment
        )

        return [
            TogetherLoader(
                game_id=self.game_id,
                name="together",
                servers_service=together_servers_service,
                github_client=self.container.clients.github,
                logger=self.container.logger
            )
        ]
