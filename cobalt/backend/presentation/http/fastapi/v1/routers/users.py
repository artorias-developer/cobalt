#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Request, Response, status, Depends, Body

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractUsersService,
    AbstractAuthService
)
from presentation.contracts.http.routers import AbstractHttpUsersRouter
from presentation.contracts.http.mappers import AbstractUsersRouterMapper
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    UserSchema,
    UserMeSchema,
    UsersGetPageSchema,
    UsersPageSchema,
    UserCreateSchema,
    UserUpdateSchema,
    UsersDeleteSchema
)


class HttpUsersRouter(AbstractHttpUsersRouter, HttpBaseRouter):
    """
    HTTP endpoints of the users. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractUsersService`.
    """
    router: APIRouter
    users_service: AbstractUsersService
    users_mapper: AbstractUsersRouterMapper

    def __init__(
        self,
        router: APIRouter,
        users_service: AbstractUsersService,
        users_mapper: AbstractUsersRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.users_service = users_service
        self.users_mapper = users_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/users",
            tags=["Users"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/batch",
            endpoint=self.delete_many,
            methods=["DELETE"],
            operation_id="users_delete_many",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.USERS_DELETE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.get_page,
            methods=["GET"],
            operation_id="users_get_page",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.USERS_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/me",
            endpoint=self.get_me,
            methods=["GET"],
            operation_id="users_get_me"
        )

        router.add_api_route(
            path="/{user_id}",
            endpoint=self.get_one,
            methods=["GET"],
            operation_id="users_get_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.USERS_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.create_one,
            methods=["POST"],
            operation_id="users_create_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.USERS_CREATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{user_id}",
            endpoint=self.update_one,
            methods=["PATCH"],
            operation_id="users_update_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.USERS_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/{user_id}",
            endpoint=self.delete_one,
            methods=["DELETE"],
            operation_id="users_delete_one",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.USERS_DELETE
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def get_page(
        self,
        schema: UsersGetPageSchema = Depends()
    ) -> UsersPageSchema:
        """
        Gets one page of users. See :meth:`AbstractUsersService.get_page`.

        Parameters:
        - schema: :class:`UsersGetPageSchema` with the page, search and sorting.

        Returns:
        - UsersPageSchema: :class:`UsersPageSchema` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        request_dto = self.users_mapper.get_page_schema_to_dto(
            schema=schema
        )

        response_dto = await self.users_service.get_page(
            dto=request_dto
        )

        return self.users_mapper.page_dto_to_schema(
            dto=response_dto
        )

    async def get_me(
        self,
        request: Request
    ) -> UserMeSchema:
        """
        Gets the signed-in user with the settings.

        Parameters:
        - request: Request of the client.

        Returns:
        - UserMeSchema: :class:`UserMeSchema` that was found.
        """
        return self.users_mapper.dto_to_me_schema(
            dto=request.state.user
        )

    async def get_one(
        self,
        user_id: int
    ) -> UserSchema:
        """
        Gets a user by the ID. See :meth:`AbstractUsersService.get_one_by_id`.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - UserSchema: :class:`UserSchema` that was found.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        response_dto = await self.users_service.get_one_by_id(
            user_id=user_id
        )

        return self.users_mapper.dto_to_schema(
            dto=response_dto
        )

    async def create_one(
        self,
        schema: UserCreateSchema = Body(...)
    ) -> UserSchema:
        """
        Creates a user. See :meth:`AbstractUsersService.create_one`.

        Parameters:
        - schema: :class:`UserCreateSchema` with the values of the new user.

        Returns:
        - UserSchema: :class:`UserSchema` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        request_dto = self.users_mapper.create_schema_to_dto(
            schema=schema
        )

        response_dto = await self.users_service.create_one(
            dto=request_dto
        )

        return self.users_mapper.dto_to_schema(
            dto=response_dto
        )

    async def update_one(
        self,
        user_id: int,
        schema: UserUpdateSchema = Body(...)
    ) -> UserSchema:
        """
        Changes a user. See :meth:`AbstractUsersService.update_one`.

        Parameters:
        - user_id: ID of the user.
        - schema: :class:`UserUpdateSchema` with the changed values.

        Returns:
        - UserSchema: :class:`UserSchema` after the change.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the role does not exist, or if the user does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        request_dto = self.users_mapper.update_schema_to_dto(
            schema=schema
        )

        response_dto = await self.users_service.update_one(
            user_id=user_id,
            dto=request_dto
        )

        return self.users_mapper.dto_to_schema(
            dto=response_dto
        )

    async def delete_one(
        self,
        user_id: int
    ) -> Response:
        """
        Deletes a user. See :meth:`AbstractUsersService.delete_one`.

        Parameters:
        - user_id: ID of the user.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the user does not exist.
        """
        await self.users_service.delete_one(
            user_id=user_id
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def delete_many(
        self,
        schema: UsersDeleteSchema = Body(...)
    ) -> Response:
        """
        Deletes several users with one statement. IDs that do not exist are skipped. See
        :meth:`AbstractUsersService.delete_many`.

        Parameters:
        - schema: :class:`UsersDeleteSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If none of the users exists.
        """
        await self.users_service.delete_many(
            user_ids=schema.root
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )
