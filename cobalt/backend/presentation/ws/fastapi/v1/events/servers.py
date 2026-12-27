#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Depends

from domain.enums import PermissionEnum
from application.contracts.managers import AbstractEventsManager
from application.contracts.services import (
    AbstractAuthService,
    AbstractServersService
)
from application.managers.events.shared import ServerEventEnum
from presentation.contracts.ws.events import AbstractWsServersEvents
from presentation.ws.fastapi.v1.routers import BaseWsRouter


class WsServersEvents(AbstractWsServersEvents, BaseWsRouter):
    """
    WebSocket events of the servers. A subscription puts the connection into a room, the data is sent to the room by the
    services and the jobs.
    """
    router: APIRouter
    events_manager: AbstractEventsManager
    servers_service: AbstractServersService

    def __init__(
        self,
        router: APIRouter,
        events_manager: AbstractEventsManager,
        servers_service: AbstractServersService,
        auth_service: AbstractAuthService
    ):
        BaseWsRouter.__init__(self, auth_service)

        self.router = router
        self.events_manager = events_manager
        self.servers_service = servers_service

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        self.events_manager.on_event(
            event=ServerEventEnum.SUBSCRIBE_STATES,
            handler=self.subscribe_states,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=ServerEventEnum.UNSUBSCRIBE_STATES,
            handler=self.unsubscribe_states,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_VIEW
                    ]
                ))
            ]
        )

    async def subscribe_states(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the state changes of all servers to a connection. See
        :meth:`AbstractServersService.subscribe_states`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.servers_service.subscribe_states(
            connection_id=connection_id
        )

    async def unsubscribe_states(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the state changes of the servers to a connection. See
        :meth:`AbstractServersService.unsubscribe_states`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.servers_service.unsubscribe_states(
            connection_id=connection_id
        )
