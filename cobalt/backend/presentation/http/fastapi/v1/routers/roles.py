#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Response, status, Depends, Body

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractRolesService,
    AbstractAuthService
)
from presentation.contracts.http.routers import AbstractHttpRolesRouter
from presentation.contracts.http.mappers import AbstractRolesRouterMapper
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    RoleSchema,
    RolesGetPageSchema,
    RolesPageSchema,
    RoleCreateSchema,
    RoleUpdateSchema,
    RolesDeleteSchema
)


class HttpRolesRouter(AbstractHttpRolesRouter, HttpBaseRouter):
    """
    HTTP endpoints of the roles. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractRolesService`.
    """
    router: APIRouter
    roles_service: AbstractRolesService
    roles_mapper: AbstractRolesRouterMapper

    def __init__(
        self,
        router: APIRouter,
        roles_service: AbstractRolesService,
        roles_mapper: AbstractRolesRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.roles_service = roles_service
        self.roles_mapper = roles_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/roles",
            tags=["Roles"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/batch",
            endpoint=self.delete_many,
            methods=["DELETE"],
            operation_id="roles_delete_many",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.ROLES_DELETE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.get_page,
            methods=["GET"],
            operation_id="roles_get_page",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.ROLES_VIEW,
                        PermissionEnum.USERS_CREATE,
                        PermissionEnum.USERS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{role_id}",
            endpoint=self.get_one,
            methods=["GET"],
            operation_id="roles_get_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.ROLES_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.create_one,
            methods=["POST"],
            operation_id="roles_create_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.ROLES_CREATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{role_id}",
            endpoint=self.update_one,
            methods=["PATCH"],
            operation_id="roles_update_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.ROLES_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{role_id}",
            endpoint=self.delete_one,
            methods=["DELETE"],
            operation_id="roles_delete_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.ROLES_DELETE
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def get_page(
        self,
        schema: RolesGetPageSchema = Depends()
    ) -> RolesPageSchema:
        """
        Gets one page of roles. See :meth:`AbstractRolesService.get_page`.

        Parameters:
        - schema: :class:`RolesGetPageSchema` with the page, search and sorting.

        Returns:
        - RolesPageSchema: :class:`RolesPageSchema` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        request_dto = self.roles_mapper.get_page_schema_to_dto(
            schema=schema
        )

        response_dto = await self.roles_service.get_page(
            dto=request_dto
        )

        return self.roles_mapper.page_dto_to_schema(
            dto=response_dto
        )

    async def get_one(
        self,
        role_id: int
    ) -> RoleSchema:
        """
        Gets a role by the ID. See :meth:`AbstractRolesService.get_one_by_id`.

        Parameters:
        - role_id: ID of the role.

        Returns:
        - RoleSchema: :class:`RoleSchema` that was found.

        Raises:
        - NotFoundError: If the role does not exist.
        """
        response_dto = await self.roles_service.get_one_by_id(
            role_id=role_id
        )

        return self.roles_mapper.dto_to_schema(
            dto=response_dto
        )

    async def create_one(
        self,
        schema: RoleCreateSchema = Body(...)
    ) -> RoleSchema:
        """
        Creates a role. See :meth:`AbstractRolesService.create_one`.

        Parameters:
        - schema: :class:`RoleCreateSchema` with the values of the new role.

        Returns:
        - RoleSchema: :class:`RoleSchema` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        request_dto = self.roles_mapper.create_schema_to_dto(
            schema=schema
        )

        response_dto = await self.roles_service.create_one(
            dto=request_dto
        )

        return self.roles_mapper.dto_to_schema(
            dto=response_dto
        )

    async def update_one(
        self,
        role_id: int,
        schema: RoleUpdateSchema = Body(...)
    ) -> RoleSchema:
        """
        Changes a role. See :meth:`AbstractRolesService.update_one`.

        Parameters:
        - role_id: ID of the role.
        - schema: :class:`RoleUpdateSchema` with the changed values.

        Returns:
        - RoleSchema: :class:`RoleSchema` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the role does not exist.
        """
        request_dto = self.roles_mapper.update_schema_to_dto(
            schema=schema
        )

        response_dto = await self.roles_service.update_one(
            role_id=role_id,
            dto=request_dto
        )

        return self.roles_mapper.dto_to_schema(
            dto=response_dto
        )

    async def delete_one(
        self,
        role_id: int
    ) -> Response:
        """
        Deletes a role. See :meth:`AbstractRolesService.delete_one`.

        Parameters:
        - role_id: ID of the role.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the role does not exist.
        """
        await self.roles_service.delete_one(
            role_id=role_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def delete_many(
        self,
        schema: RolesDeleteSchema = Body(...)
    ) -> Response:
        """
        Deletes several roles with one statement. IDs that do not exist are skipped. See
        :meth:`AbstractRolesService.delete_many`.

        Parameters:
        - schema: :class:`RolesDeleteSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If none of the roles exists.
        """
        await self.roles_service.delete_many(
            role_ids=schema.root
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )