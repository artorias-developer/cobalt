#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import List, Dict, TYPE_CHECKING

from domain.exceptions import (
    NotFoundError,
    ValidationError
)
from domain.value_objects import LoaderVersion
from application.contracts.games import AbstractLoader
from application.dtos import (
    GameDto,
    GameCreateDto,
    LoaderDto,
    LoaderCreateDto,
    LoaderUpdateDto
)
if TYPE_CHECKING:
    from composition.dataclasses import ApplicationContainer


class AbstractGameModule(ABC):
    """
    Game of the dashboard with its loaders. A new game is added by a class like this one, the rest of the application
    finds it by the name.
    """
    UPDATE_THRESHOLD_HOURS: int = 12
    loaders: Dict[str, AbstractLoader]

    game_id: int
    name: str
    has_logs_timestamp: bool
    app_containers_dir: Path
    host_containers_dir: Path
    container: "ApplicationContainer"

    def __init__(
        self,
        name: str,
        has_logs_timestamp: bool,
        app_containers_dir: Path,
        host_containers_dir: Path,
        container: "ApplicationContainer"
    ):
        self.name = name
        self.has_logs_timestamp = has_logs_timestamp
        self.app_containers_dir = app_containers_dir
        self.host_containers_dir = host_containers_dir
        self.container = container

        self.loaders = {}

    async def _create_game(self) -> GameDto:
        """
        Adds a game.

        Parameters:
        - None.

        Returns:
        - GameDto: :class:`GameDto`.
        """
        create_dto = GameCreateDto(
            name=self.name
        )

        game = await self.container.services.games.create_one(
            dto=create_dto
        )

        return game

    def _should_update_loader(
        self,
        existing_loader: LoaderDto
    ) -> bool:
        """
        Checks if loader should be updated based on last update time.

        Parameters:
        - existing_loader: :class:`LoaderDto`.

        Returns:
        - bool: True if loader should be updated, False otherwise.
        """
        time_since_update = datetime.now(timezone.utc) - existing_loader.updated_at
        threshold = timedelta(hours=self.UPDATE_THRESHOLD_HOURS)

        if time_since_update < threshold:
            return False

        return True

    async def _get_valid_versions(
        self,
        loader: AbstractLoader
    ) -> List[str]:
        """
        Gets the versions of a loader from their source. A version that cannot be stored (its name is too long) is left
        out and logged, so it does not stop the update of the others.

        Parameters:
        - loader: :class:`AbstractLoader` of the game module.

        Returns:
        - List: Versions that can be stored.
        """
        valid_versions = []

        for version in await loader.get_versions():
            try:
                LoaderVersion(version)
            except ValidationError:
                self.container.logger.warning(
                    f'Version "{version}" of loader "{loader.name}" for "{self.name}" is skipped: invalid name.'
                )
            else:
                valid_versions.append(version)

        return valid_versions

    async def _create_loader(
        self,
        loader: AbstractLoader
    ) -> LoaderDto:
        """
        Creates a loader.

        Parameters:
        - loader: :class:`AbstractLoader` of the game module.

        Returns:
        - LoaderDto: :class:`LoaderDto`.
        """
        versions = await self._get_valid_versions(loader)

        request_dto = LoaderCreateDto(
            name=loader.name,
            versions=versions
        )

        created_loader = await self.container.services.loaders.create_one(
            game_id=loader.game_id,
            dto=request_dto
        )

        return created_loader

    async def _update_loader(
        self,
        loader: AbstractLoader,
        existing_loader: LoaderDto
    ) -> None:
        """
        Updates an existing loader if update threshold is met. New versions are added before the known ones, which stay
        available even if the source no longer lists them or could not be reached. Unsupported versions are removed.

        Parameters:
        - loader: :class:`AbstractLoader` of the game module.
        - existing_loader: :class:`LoaderDto`.

        Returns:
        - None.
        """
        if not self._should_update_loader(existing_loader):
            return

        versions = await self._get_valid_versions(loader)

        kept_versions = [
            version
            for version in existing_loader.versions
            if version not in loader.get_unsupported_versions()
        ]

        if not set(kept_versions) <= set(versions):
            versions = [version for version in versions if version not in kept_versions] + kept_versions

        request_dto = LoaderUpdateDto(
            id=existing_loader.id,
            versions=versions
        )

        await self.container.services.loaders.update_one(
            game_id=existing_loader.game_id,
            dto=request_dto
        )

    async def update_loaders(self) -> None:
        """
        Checks all registered loaders and updates their versions if the update threshold has been reached.

        Parameters:
        - None.

        Returns:
        - None.
        """
        for _, loader in self.loaders.items():
            try:
                existing_loader = await self.container.services.loaders.get_one_by_name(
                    game_id=loader.game_id,
                    name=loader.name
                )

                await self._update_loader(
                    loader=loader,
                    existing_loader=existing_loader
                )
            except Exception:
                self.container.logger.exception(f'Error while updating loader "{loader.name}" for "{self.name}":')

    async def setup_game(self) -> None:
        """
        Finds the game in the database, or adds it on the first start.

        Parameters:
        - None.

        Returns:
        - None.
        """
        try:
            game = await self.container.services.games.get_one_by_name(
                name=self.name
            )
        except NotFoundError:
            game = await self._create_game()

        self.game_id = game.id

    async def setup_loaders(self) -> None:
        """
        Sets up game module loaders. A loader that already exists is registered with its stored versions even if
        updating them fails, so its servers stay manageable.

        Parameters:
        - None.

        Returns:
        - None.
        """
        loaders = self.get_loaders()

        for loader in loaders:
            try:
                game_loader = await self.container.services.loaders.get_one_by_name(
                    game_id=self.game_id,
                    name=loader.name
                )
            except NotFoundError:
                try:
                    game_loader = await self._create_loader(
                        loader=loader
                    )
                except Exception:
                    self.container.logger.exception(
                        f'Error while creating loader "{loader.name}" for "{self.name}":'
                    )

                    continue
            except Exception:
                self.container.logger.exception(f'Error while setup loader "{loader.name}" for "{self.name}":')

                continue
            else:
                try:
                    await self._update_loader(
                        loader=loader,
                        existing_loader=game_loader
                    )
                except Exception:
                    self.container.logger.exception(
                        f'Error while updating loader "{loader.name}" for "{self.name}":'
                    )

            self.loaders[game_loader.name] = loader

    @abstractmethod
    def get_loaders(self) -> List:
        """
        Creates the loaders of the game. :meth:`AbstractGameModule.setup_loaders` registers them.

        Parameters:
        - None.

        Returns:
        - List: Loaders of the game.
        """
        ...
