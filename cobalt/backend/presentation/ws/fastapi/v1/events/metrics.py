#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Depends

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractAuthService,
    AbstractMetricsService
)
from application.contracts.managers import AbstractEventsManager
from application.managers.events.shared import MetricEventEnum
from application.dtos import (
    MetricsSubscribeServerDto,
    MetricsUnsubscribeServerDto
)
from presentation.contracts.ws.events import AbstractWsMetricsEvents
from presentation.ws.fastapi.v1.routers import BaseWsRouter


class WsMetricsEvents(AbstractWsMetricsEvents, BaseWsRouter):
    """
    WebSocket events of the metrics. A subscription puts the connection into a room, the data is sent to the room by the
    services and the jobs.
    """
    router: APIRouter
    events_manager: AbstractEventsManager
    metrics_service: AbstractMetricsService

    def __init__(
        self,
        router: APIRouter,
        events_manager: AbstractEventsManager,
        metrics_service: AbstractMetricsService,
        auth_service: AbstractAuthService
    ):
        BaseWsRouter.__init__(self, auth_service)

        self.router = router
        self.events_manager = events_manager
        self.metrics_service = metrics_service

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        self.events_manager.on_event(
            event=MetricEventEnum.SUBSCRIBE_HOST_CPU,
            handler=self.subscribe_host_cpu,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_CPU_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=MetricEventEnum.UNSUBSCRIBE_HOST_CPU,
            handler=self.unsubscribe_host_cpu,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_CPU_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=MetricEventEnum.SUBSCRIBE_HOST_RAM,
            handler=self.subscribe_host_ram,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_RAM_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=MetricEventEnum.UNSUBSCRIBE_HOST_RAM,
            handler=self.unsubscribe_host_ram,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_RAM_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=MetricEventEnum.SUBSCRIBE_SERVER_CPU,
            handler=self.subscribe_server_cpu,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_CPU_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=MetricEventEnum.UNSUBSCRIBE_SERVER_CPU,
            handler=self.unsubscribe_server_cpu,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_CPU_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=MetricEventEnum.SUBSCRIBE_SERVER_RAM,
            handler=self.subscribe_server_ram,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_RAM_VIEW
                    ]
                ))
            ]
        )

        self.events_manager.on_event(
            event=MetricEventEnum.UNSUBSCRIBE_SERVER_RAM,
            handler=self.unsubscribe_server_ram,
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_RAM_VIEW
                    ]
                ))
            ]
        )

    async def subscribe_host_cpu(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the CPU load of the host to a connection. See :meth:`AbstractMetricsService.subscribe_host_cpu`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.metrics_service.subscribe_host_cpu(
            connection_id=connection_id
        )

    async def unsubscribe_host_cpu(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the CPU load of the host to a connection. See :meth:`AbstractMetricsService.unsubscribe_host_cpu`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.metrics_service.unsubscribe_host_cpu(
            connection_id=connection_id
        )

    async def subscribe_host_ram(
        self,
        connection_id: int
    ) -> None:
        """
        Starts sending the memory usage of the host to a connection. See
        :meth:`AbstractMetricsService.subscribe_host_ram`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.metrics_service.subscribe_host_ram(
            connection_id=connection_id
        )

    async def unsubscribe_host_ram(
        self,
        connection_id: int
    ) -> None:
        """
        Stops sending the memory usage of the host to a connection. See
        :meth:`AbstractMetricsService.unsubscribe_host_ram`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.

        Returns:
        - None.
        """
        await self.metrics_service.unsubscribe_host_ram(
            connection_id=connection_id
        )

    async def subscribe_server_cpu(
        self,
        connection_id: int,
        dto: MetricsSubscribeServerDto
    ) -> None:
        """
        Starts sending the CPU load of a server to a connection. See
        :meth:`AbstractMetricsService.subscribe_server_cpu`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsSubscribeServerDto`.

        Returns:
        - None.
        """
        await self.metrics_service.subscribe_server_cpu(
            connection_id=connection_id,
            dto=dto
        )

    async def unsubscribe_server_cpu(
        self,
        connection_id: int,
        dto: MetricsUnsubscribeServerDto
    ) -> None:
        """
        Stops sending the CPU load of a server to a connection. See
        :meth:`AbstractMetricsService.unsubscribe_server_cpu`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsUnsubscribeServerDto`.

        Returns:
        - None.
        """
        await self.metrics_service.unsubscribe_server_cpu(
            connection_id=connection_id,
            dto=dto
        )

    async def subscribe_server_ram(
        self,
        connection_id: int,
        dto: MetricsSubscribeServerDto
    ) -> None:
        """
        Starts sending the memory usage of a server to a connection. See
        :meth:`AbstractMetricsService.subscribe_server_ram`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsSubscribeServerDto`.

        Returns:
        - None.
        """
        await self.metrics_service.subscribe_server_ram(
            connection_id=connection_id,
            dto=dto
        )

    async def unsubscribe_server_ram(
        self,
        connection_id: int,
        dto: MetricsUnsubscribeServerDto
    ) -> None:
        """
        Stops sending the memory usage of a server to a connection. See
        :meth:`AbstractMetricsService.unsubscribe_server_ram`.

        Parameters:
        - connection_id: ID of the WebSocket connection. Every browser tab has its own.
        - dto: :class:`MetricsUnsubscribeServerDto`.

        Returns:
        - None.
        """
        await self.metrics_service.unsubscribe_server_ram(
            connection_id=connection_id,
            dto=dto
        )
