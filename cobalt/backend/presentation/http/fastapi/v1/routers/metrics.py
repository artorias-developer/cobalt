#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from fastapi import APIRouter, Depends

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractAuthService,
    AbstractMetricsService
)
from presentation.contracts.http.mappers import AbstractMetricsRouterMapper
from presentation.contracts.http.routers import AbstractHttpMetricsRouter
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    MetricSchema,
    MetricDiskSchema
)


class HttpMetricsRouter(AbstractHttpMetricsRouter, HttpBaseRouter):
    """
    HTTP endpoints of the metrics. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractMetricsService`.
    """
    router: APIRouter
    metrics_service: AbstractMetricsService
    metrics_mapper: AbstractMetricsRouterMapper

    def __init__(
        self,
        router: APIRouter,
        metrics_service: AbstractMetricsService,
        metrics_mapper: AbstractMetricsRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.metrics_service = metrics_service
        self.metrics_mapper = metrics_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/metrics",
            tags=["Metrics"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/host/disk",
            endpoint=self.host_disk,
            methods=["GET"],
            operation_id="metrics_host_disk",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_DISK_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/host/cpu/last",
            endpoint=self.host_last_cpu,
            methods=["GET"],
            operation_id="metrics_host_last_cpu",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_CPU_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/host/ram/last",
            endpoint=self.host_last_ram,
            methods=["GET"],
            operation_id="metrics_host_last_ram",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_RAM_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/host/cpu/all",
            endpoint=self.host_all_cpu,
            methods=["GET"],
            operation_id="metrics_host_all_cpu",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_CPU_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/host/ram/all",
            endpoint=self.host_all_ram,
            methods=["GET"],
            operation_id="metrics_host_all_ram",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.DASHBOARD_RAM_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/servers/{server_id}/cpu/last",
            endpoint=self.server_last_cpu,
            methods=["GET"],
            operation_id="metrics_server_last_cpu",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_CPU_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/servers/{server_id}/ram/last",
            endpoint=self.server_last_ram,
            methods=["GET"],
            operation_id="metrics_server_last_ram",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_RAM_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/servers/{server_id}/cpu/all",
            endpoint=self.server_all_cpu,
            methods=["GET"],
            operation_id="metrics_server_all_cpu",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_CPU_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/servers/{server_id}/ram/all",
            endpoint=self.server_all_ram,
            methods=["GET"],
            operation_id="metrics_server_all_ram",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_RAM_VIEW
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def host_disk(
        self,
        refresh: bool = False
    ) -> MetricDiskSchema:
        """
        Gets the disk space of the host. It is cached until the next check. See
        :meth:`AbstractMetricsService.host_disk`.

        Parameters:
        - refresh: True to check the disk now and not use the cached value.

        Returns:
        - MetricDiskSchema: :class:`MetricDiskSchema`.
        """
        response_dto = await self.metrics_service.host_disk(
            refresh=refresh
        )

        return self.metrics_mapper.disk_dto_to_schema(
            dto=response_dto
        )

    async def host_last_cpu(self) -> MetricSchema:
        """
        Gets the latest CPU load of the host. See :meth:`AbstractMetricsService.host_last_cpu`.

        Parameters:
        - None.

        Returns:
        - MetricSchema: :class:`MetricSchema` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dto = await self.metrics_service.host_last_cpu()

        return self.metrics_mapper.dto_to_schema(
            dto=response_dto
        )

    async def host_last_ram(self) -> MetricSchema:
        """
        Gets the latest memory usage of the host. See :meth:`AbstractMetricsService.host_last_ram`.

        Parameters:
        - None.

        Returns:
        - MetricSchema: :class:`MetricSchema` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dto = await self.metrics_service.host_last_ram()

        return self.metrics_mapper.dto_to_schema(
            dto=response_dto
        )

    async def host_all_cpu(self) -> List[MetricSchema]:
        """
        Gets the history of the CPU load of the host for the chart. See :meth:`AbstractMetricsService.host_all_cpu`.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricSchema` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dtos = await self.metrics_service.host_all_cpu()

        return self.metrics_mapper.dtos_to_schemas(
            dtos=response_dtos
        )

    async def host_all_ram(self) -> List[MetricSchema]:
        """
        Gets the history of the memory usage of the host for the chart. See :meth:`AbstractMetricsService.host_all_ram`.

        Parameters:
        - None.

        Returns:
        - List: :class:`MetricSchema` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dtos = await self.metrics_service.host_all_ram()

        return self.metrics_mapper.dtos_to_schemas(
            dtos=response_dtos
        )

    async def server_last_cpu(
        self,
        server_id: int
    ) -> MetricSchema:
        """
        Gets the latest CPU load of a server. See :meth:`AbstractMetricsService.server_last_cpu`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - MetricSchema: :class:`MetricSchema` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dto = await self.metrics_service.server_last_cpu(
            server_id=server_id
        )

        return self.metrics_mapper.dto_to_schema(
            dto=response_dto
        )

    async def server_last_ram(
        self,
        server_id: int
    ) -> MetricSchema:
        """
        Gets the latest memory usage of a server. See :meth:`AbstractMetricsService.server_last_ram`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - MetricSchema: :class:`MetricSchema` with the latest value.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dto = await self.metrics_service.server_last_ram(
            server_id=server_id
        )

        return self.metrics_mapper.dto_to_schema(
            dto=response_dto
        )

    async def server_all_cpu(
        self,
        server_id: int
    ) -> List[MetricSchema]:
        """
        Gets the history of the CPU load of a server for the chart. See :meth:`AbstractMetricsService.server_all_cpu`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - List: :class:`MetricSchema` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dtos = await self.metrics_service.server_all_cpu(
            server_id=server_id
        )

        return self.metrics_mapper.dtos_to_schemas(
            dtos=response_dtos
        )

    async def server_all_ram(
        self,
        server_id: int
    ) -> List[MetricSchema]:
        """
        Gets the history of the memory usage of a server for the chart. See
        :meth:`AbstractMetricsService.server_all_ram`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - List: :class:`MetricSchema` objects, from old to new.

        Raises:
        - NotFoundError: If there are no metrics yet.
        """
        response_dtos = await self.metrics_service.server_all_ram(
            server_id=server_id
        )

        return self.metrics_mapper.dtos_to_schemas(
            dtos=response_dtos
        )