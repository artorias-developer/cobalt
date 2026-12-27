#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Depends

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractAuthService,
    AbstractLogsService
)
from application.contracts.managers import AbstractEventsManager
from application.managers.events.shared import LogEventEnum
from application.dtos import (
    LogsSubscribeServerDto,
    LogsUnsubscribeServerDto
)
from presentation.contracts.ws.events import AbstractWsLogsEvents
from presentation.ws.fastapi.v1.routers import BaseWsRouter


class WsLogsEvents(AbstractWsLogsEvents, BaseWsRouter):
    """
    WebSocket events of the logs. A subscription puts the connection into a room, the data is sent to the room by the
    services and the jobs.
    """
    router: APIRouter
    events_manager: AbstractEventsManager
    logs_service: AbstractLogsService

    def __init__(
        self,
        router: APIRouter,
        events_manager: AbstractEventsManager,
        logs_service: AbstractLogsService,
        auth_service: AbstractAuthService
    ):
        BaseWsRouter.__init__(self, auth_service)

        self.router = router
        self.events_manager = events_manager
        self.logs_service = logs_service

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        self.events_manager.on_event(
            event=LogEventEnum.SUBSCRIBE_HOST,
            handler=self.subscribe_host,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_LOGS_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=LogEventEnum.SUBSCRIBE_SERVER,
            handler=self.subscribe_server,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_LOGS_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=LogEventEnum.UNSUBSCRIBE_HOST,
            handler=self.unsubscribe_host,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_LOGS_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=LogEventEnum.UNSUBSCRIBE_SERVER,
            handler=self.unsubscribe_server,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_LOGS_VIEW
                    ]
                ))
            ]
        )

    async def subscribe_host(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the new log lines of the host to a connection. See :meth:`AbstractLogsService.subscribe_host`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.logs_service.subscribe_host(
            connection_id=connection_id
        )

    async def subscribe_server(
        self,
        connection_id: int,
        dto: LogsSubscribeServerDto
    ) -> None:
        """
        Starts sending the new log lines of a server to a connection. See :meth:`AbstractLogsService.subscribe_server`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`LogsSubscribeServerDto`.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        await self.logs_service.subscribe_server(
            connection_id=connection_id,
            dto=dto
        )

    async def unsubscribe_host(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the new log lines of the host to a connection. See :meth:`AbstractLogsService.unsubscribe_host`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.logs_service.unsubscribe_host(
            connection_id=connection_id
        )

    async def unsubscribe_server(
        self,
        connection_id: int,
        dto: LogsUnsubscribeServerDto
    ) -> None:
        """
        Stops sending the new log lines of a server to a connection. See :meth:`AbstractLogsService.unsubscribe_server`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`LogsUnsubscribeServerDto`.

        Returns:
        - None.
        """
        await self.logs_service.unsubscribe_server(
            connection_id=connection_id,
            dto=dto
        )
