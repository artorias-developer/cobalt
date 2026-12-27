#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import APIRouter, Request, Response, Body, status, Depends

from application.contracts.services import AbstractAuthService
from presentation.contracts.http.mappers import AbstractAuthRouterMapper
from presentation.contracts.http.routers import AbstractHttpAuthRouter
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    AuthLoginSchema,
    AuthChangeCredentialsSchema
)
from presentation.shared import CookieConstants


class HttpAuthRouter(AbstractHttpAuthRouter, HttpBaseRouter):
    """
    HTTP endpoints of the authentication. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractAuthService`.
    """
    router: APIRouter
    auth_service: AbstractAuthService
    auth_mapper: AbstractAuthRouterMapper

    def __init__(
        self,
        router: APIRouter,
        auth_service: AbstractAuthService,
        auth_mapper: AbstractAuthRouterMapper
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.auth_service = auth_service
        self.auth_mapper = auth_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/auth",
            tags=["Auth"]
        )

        router.add_api_route(
            path="/login",
            endpoint=self.login,
            methods=["POST"],
            operation_id="auth_login"
        )

        router.add_api_route(
            path="/logout",
            endpoint=self.logout,
            methods=["POST"],
            operation_id="auth_logout"
        )

        router.add_api_route(
            path="/credentials",
            endpoint=self.update_credentials,
            methods=["PATCH"],
            operation_id="auth_update_credentials",
            dependencies=[
                Depends(self.session_required)
            ]
        )

        self.router.include_router(router)

    async def login(
        self,
        request: Request,
        schema: AuthLoginSchema = Body(...)
    ) -> Response:
        """
        Signs the user in and sets the session cookie. See :meth:`AbstractAuthService.login`.

        Parameters:
        - request: Request of the client.
        - schema: :class:`AuthLoginSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - ValidationError: If a value is not valid.
        - AuthenticationError: If the login or the password is wrong.
        - UnexpectedError: If the cache cannot be reached.
        """
        request_dto = self.auth_mapper.login_schema_to_dto(
            schema=schema
        )

        response_dto = await self.auth_service.login(
            old_session_id=request.cookies.get(CookieConstants.SESSION_KEY),
            dto=request_dto
        )

        response = Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

        response.set_cookie(
            key=CookieConstants.SESSION_KEY,
            value=response_dto.session_id,
            httponly=True,
            secure=True,
            samesite="strict",
            path="/",
            max_age=CookieConstants.EXPIRATION_SECONDS
        )

        user_dto = await self.auth_service.get_session_user(
            session_id=response_dto.session_id
        )

        if user_dto:
            response.set_cookie(
                key=CookieConstants.LANGUAGE_KEY,
                value=user_dto.settings.language,
                httponly=False,
                secure=True,
                samesite="strict",
                path="/",
                max_age=CookieConstants.EXPIRATION_SECONDS
            )

        return response

    async def logout(
        self,
        request: Request
    ) -> Response:
        """
        Signs the user out and deletes the session cookie. See :meth:`AbstractAuthService.logout`.

        Parameters:
        - request: Request of the client.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - UnexpectedError: If the cache cannot be reached.
        """
        session_id = request.cookies.get(CookieConstants.SESSION_KEY)

        if session_id:
            await self.auth_service.logout(
                session_id=session_id
            )

        response = Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

        response.delete_cookie(
            key=CookieConstants.SESSION_KEY,
            path="/"
        )

        return response

    async def update_credentials(
        self,
        request: Request,
        schema: AuthChangeCredentialsSchema = Body(...)
    ) -> Response:
        """
        Changes the login or the password of the signed-in user. The current session stays valid. See
        :meth:`AbstractAuthService.update_credentials`.

        Parameters:
        - request: Request of the client.
        - schema: :class:`AuthChangeCredentialsSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - NotFoundError: If the user does not exist, or if the role does not exist.
        - ValidationError: If the new password comes without the current one, or if a value is not valid.
        - ConflictError: If the current password is wrong, or if the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason, or if the cache cannot be reached.
        """
        request_dto = self.auth_mapper.change_credentials_schema_to_dto(
            schema=schema
        )

        await self.auth_service.update_credentials(
            user_id=request.state.user.id,
            dto=request_dto,
            session_id=request.cookies.get(CookieConstants.SESSION_KEY)
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )
