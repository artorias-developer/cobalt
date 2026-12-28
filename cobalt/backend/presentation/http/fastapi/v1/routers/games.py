#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Depends

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractGamesService,
    AbstractAuthService
)
from presentation.contracts.http.routers import AbstractHttpGamesRouter
from presentation.contracts.http.mappers import AbstractGamesRouterMapper
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    GameSchema,
    GamesGetPageSchema,
    GamesPageSchema
)


class HttpGamesRouter(AbstractHttpGamesRouter, HttpBaseRouter):
    """
    HTTP endpoints of the games. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractGamesService`.
    """
    router: APIRouter
    games_service: AbstractGamesService
    games_mapper: AbstractGamesRouterMapper

    def __init__(
        self,
        router: APIRouter,
        games_service: AbstractGamesService,
        games_mapper: AbstractGamesRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.games_service = games_service
        self.games_mapper = games_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/games",
            tags=["Games"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.get_page,
            methods=["GET"],
            operation_id="games_get_page",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.GAMES_VIEW,
                        PermissionEnum.SERVERS_CREATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{game_id}",
            endpoint=self.get_one,
            methods=["GET"],
            operation_id="games_get_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.GAMES_VIEW,
                        PermissionEnum.SERVERS_CREATE,
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def get_page(
        self,
        schema: GamesGetPageSchema = Depends()
    ) -> GamesPageSchema:
        """
        Gets one page of games. See :meth:`AbstractGamesService.get_page`.

        Parameters:
        - schema: :class:`GamesGetPageSchema` with the page, search and sorting.

        Returns:
        - GamesPageSchema: :class:`GamesPageSchema` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If no game is found.
        """
        request_dto = self.games_mapper.get_page_schema_to_dto(
            schema=schema
        )

        response_dto = await self.games_service.get_page(
            dto=request_dto
        )

        return self.games_mapper.page_dto_to_schema(
            dto=response_dto
        )

    async def get_one(
        self,
        game_id: int
    ) -> GameSchema:
        """
        Gets a game by the ID. See :meth:`AbstractGamesService.get_one_by_id`.

        Parameters:
        - game_id: ID of the game.

        Returns:
        - GameSchema: :class:`GameSchema` that was found.

        Raises:
        - NotFoundError: If the game does not exist.
        """
        response_dto = await self.games_service.get_one_by_id(
            game_id=game_id
        )

        return self.games_mapper.dto_to_schema(
            dto=response_dto
        )