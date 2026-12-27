#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from fastapi import APIRouter, Depends

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractAuthService,
    AbstractLogsService
)
from presentation.contracts.http.mappers import AbstractLogsRouterMapper
from presentation.contracts.http.routers import AbstractHttpLogsRouter
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import LogSchema


class HttpLogsRouter(AbstractHttpLogsRouter, HttpBaseRouter):
    """
    HTTP endpoints of the logs. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractLogsService`.
    """
    router: APIRouter
    logs_service: AbstractLogsService
    logs_mapper: AbstractLogsRouterMapper

    def __init__(
        self,
        router: APIRouter,
        logs_service: AbstractLogsService,
        logs_mapper: AbstractLogsRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.logs_service = logs_service
        self.logs_mapper = logs_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/logs",
            tags=["Logs"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/host",
            endpoint=self.host_all,
            methods=["GET"],
            operation_id="logs_host_all",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_LOGS_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/servers/{server_id}",
            endpoint=self.server_all,
            methods=["GET"],
            operation_id="logs_server_all",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_LOGS_VIEW
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def host_all(self) -> List[LogSchema]:
        """
        Gets the latest log lines of the dashboard. See :meth:`AbstractLogsService.host_all`.

        Parameters:
        - None.

        Returns:
        - List: :class:`LogSchema` objects, from old to new.

        Raises:
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        - NotFoundError: If the container does not exist, or if the dashboard has not written any logs.
        """
        response_dtos = await self.logs_service.host_all()

        return self.logs_mapper.dtos_to_schemas(
            dtos=response_dtos
        )

    async def server_all(
        self,
        server_id: int
    ) -> List[LogSchema]:
        """
        Gets the latest console lines of a server. See :meth:`AbstractLogsService.server_all`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - List: :class:`LogSchema` objects, from old to new.

        Raises:
        - NotFoundError: If the server does not exist, if the container does not exist, or if the server has not written
          any logs.
        - UnexpectedError: If the container engine reports an error or cannot be reached.
        """
        response_dtos = await self.logs_service.server_all(
            server_id=server_id
        )

        return self.logs_mapper.dtos_to_schemas(
            dtos=response_dtos
        )
