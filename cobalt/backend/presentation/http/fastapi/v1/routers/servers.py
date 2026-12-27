#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Response, status, Depends, Body

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractServersService,
    AbstractAuthService
)
from presentation.contracts.http.routers import AbstractHttpServersRouter
from presentation.contracts.http.mappers import AbstractServersRouterMapper
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    ServerSchema,
    ServersGetPageSchema,
    ServersPageSchema,
    ServerCreateSchema,
    ServerUpdateSchema,
    ServerUpgradeSchema,
    ServersDeleteSchema,
    ServerExecuteSchema,
    ServerStatusSchema
)


class HttpServersRouter(AbstractHttpServersRouter, HttpBaseRouter):
    """
    HTTP endpoints of the servers. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractServersService`.
    """
    router: APIRouter
    servers_service: AbstractServersService
    servers_mapper: AbstractServersRouterMapper

    def __init__(
        self,
        router: APIRouter,
        servers_service: AbstractServersService,
        servers_mapper: AbstractServersRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.servers_service = servers_service
        self.servers_mapper = servers_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/servers",
            tags=["Servers"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/batch",
            endpoint=self.delete_many,
            methods=["DELETE"],
            operation_id="servers_delete_many",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_DELETE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.get_page,
            methods=["GET"],
            operation_id="servers_get_page",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}",
            endpoint=self.get_one,
            methods=["GET"],
            operation_id="servers_get_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.create_one,
            methods=["POST"],
            operation_id="servers_create_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_CREATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}",
            endpoint=self.update_one,
            methods=["PATCH"],
            operation_id="servers_update_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}/upgrade",
            endpoint=self.upgrade_one,
            methods=["PATCH"],
            operation_id="servers_upgrade_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}",
            endpoint=self.delete_one,
            methods=["DELETE"],
            operation_id="servers_delete_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_DELETE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}/cancel",
            endpoint=self.cancel_one,
            methods=["POST"],
            operation_id="servers_cancel_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVERS_CREATE,
                        PermissionEnum.SERVER_SETTINGS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}/start",
            endpoint=self.start,
            methods=["POST"],
            operation_id="servers_start",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_START
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}/stop",
            endpoint=self.stop,
            methods=["POST"],
            operation_id="servers_stop",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_STOP
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}/restart",
            endpoint=self.restart,
            methods=["POST"],
            operation_id="servers_restart",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_START
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}/execute",
            endpoint=self.execute,
            methods=["POST"],
            operation_id="servers_execute",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_CONSOLE_EXECUTE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{server_id}/status",
            endpoint=self.status,
            methods=["GET"],
            operation_id="servers_status",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_VIEW
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def get_page(
        self,
        schema: ServersGetPageSchema = Depends()
    ) -> ServersPageSchema:
        """
        Gets one page of servers. See :meth:`AbstractServersService.get_page`.

        Parameters:
        - schema: :class:`ServersGetPageSchema` with the page, search and sorting.

        Returns:
        - ServersPageSchema: :class:`ServersPageSchema` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        request_dto = self.servers_mapper.get_page_schema_to_dto(
            schema=schema
        )

        response_dto = await self.servers_service.get_page(
            dto=request_dto
        )

        return self.servers_mapper.page_dto_to_schema(
            dto=response_dto
        )

    async def get_one(
        self,
        server_id: int
    ) -> ServerSchema:
        """
        Gets a server by the ID. See :meth:`AbstractServersService.get_one_by_id`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - ServerSchema: :class:`ServerSchema` that was found.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        response_dto = await self.servers_service.get_one_by_id(
            server_id=server_id
        )

        return self.servers_mapper.dto_to_schema(
            dto=response_dto
        )

    async def create_one(
        self,
        schema: ServerCreateSchema = Body(...)
    ) -> ServerSchema:
        """
        Creates a server and puts its installation into the queue. See :meth:`AbstractServersService.create_one`.

        Parameters:
        - schema: :class:`ServerCreateSchema` with the values of the new server.

        Returns:
        - ServerSchema: :class:`ServerSchema` that was created.

        Raises:
        - NotFoundError: If the game does not have this loader, if the loader does not have this version, or if the game
          or the loader does not exist or is not enabled.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
        """
        request_dto = self.servers_mapper.create_schema_to_dto(
            schema=schema
        )

        response_dto = await self.servers_service.create_one(
            dto=request_dto
        )

        return self.servers_mapper.dto_to_schema(
            dto=response_dto
        )

    async def update_one(
        self,
        server_id: int,
        schema: ServerUpdateSchema = Body(...)
    ) -> ServerSchema:
        """
        Changes a server. See :meth:`AbstractServersService.update_one`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`ServerUpdateSchema` with the changed values.

        Returns:
        - ServerSchema: :class:`ServerSchema` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server does not exist.
        """
        request_dto = self.servers_mapper.update_schema_to_dto(
            schema=schema
        )

        response_dto = await self.servers_service.update_one(
            server_id=server_id,
            dto=request_dto
        )

        return self.servers_mapper.dto_to_schema(
            dto=response_dto
        )

    async def upgrade_one(
        self,
        server_id: int,
        schema: ServerUpgradeSchema = Body(...)
    ) -> Response:
        """
        Starts the upgrade of a server to a newer version. It goes on in the queue. See
        :meth:`AbstractServersService.upgrade_one`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`ServerUpgradeSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the server does not exist, if the game or the loader does not exist or is not enabled, or if
          the loader does not have this version.
        - ConflictError: If the server is still being installed, if the server is already being upgraded, if the server
          is being deleted, if the game does not support upgrades, if the server already has this version, or if the
          version is not newer than the installed one.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        """
        request_dto = self.servers_mapper.upgrade_schema_to_dto(
            schema=schema
        )

        await self.servers_service.upgrade_one(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def delete_one(
        self,
        server_id: int
    ) -> Response:
        """
        Puts the deletion of a server with the containers and files into the queue. See
        :meth:`AbstractServersService.delete_one`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the state of a server has changed
          in the meantime.
        """
        await self.servers_service.delete_one(
            server_id=server_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def delete_many(
        self,
        schema: ServersDeleteSchema = Body(...)
    ) -> Response:
        """
        Puts the deletion of several servers with the containers and files into the queue. See
        :meth:`AbstractServersService.delete_many`.

        Parameters:
        - schema: :class:`ServersDeleteSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If a server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If a server is being installed, upgraded or deleted, or if the state of a server has changed in
          the meantime.
        """
        await self.servers_service.delete_many(
            server_ids=schema.root
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def cancel_one(
        self,
        server_id: int
    ) -> Response:
        """
        Cancels the installation or the upgrade that is running for a server. See
        :meth:`AbstractServersService.cancel_one`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If no installation or upgrade is running.
        """
        await self.servers_service.cancel_one(
            server_id=server_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def start(
        self,
        server_id: int
    ) -> Response:
        """
        Starts the container of a server. See :meth:`AbstractServersService.start`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        await self.servers_service.start(
            server_id=server_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def stop(
        self,
        server_id: int
    ) -> Response:
        """
        Stops the container of a server and waits until the game has saved the world. See
        :meth:`AbstractServersService.stop`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        await self.servers_service.stop(
            server_id=server_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def restart(
        self,
        server_id: int
    ) -> Response:
        """
        Stops the container of a server and starts it again. See :meth:`AbstractServersService.restart`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        await self.servers_service.restart(
            server_id=server_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def execute(
        self,
        server_id: int,
        schema: ServerExecuteSchema = Body(...)
    ) -> Response:
        """
        Sends a command to the console of the game. Its answer comes with the logs. See
        :meth:`AbstractServersService.execute`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`ServerExecuteSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - ValidationError: If the command has control characters such as a line break, or if a value is not valid.
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, if the server is not installed, or if
          the server is not running.
        """
        request_dto = self.servers_mapper.execute_schema_to_dto(
            schema=schema
        )

        await self.servers_service.execute(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def status(
        self,
        server_id: int
    ) -> ServerStatusSchema:
        """
        Gets whether the container of a server runs and the port of the server. See
        :meth:`AbstractServersService.status`.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - ServerStatusSchema: :class:`ServerStatusSchema`.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        """
        response_dto = await self.servers_service.status(
            server_id=server_id
        )

        return self.servers_mapper.status_dto_to_schema(
            dto=response_dto
        )