#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Callable, List

from fastapi import Request

from domain.exceptions import (
    AuthenticationError,
    PermissionsError
)
from domain.enums import PermissionEnum
from application.contracts.services import AbstractAuthService
from application.dtos import UserDto


class HttpBaseRouter:
    """
    Base of the HTTP routers with the checks of the session and the permissions.
    """
    auth_service: AbstractAuthService

    def __init__(
        self,
        auth_service: AbstractAuthService
    ):
        self.auth_service = auth_service

    async def session_required(
        self,
        request: Request
    ) -> UserDto:
        """
        Dependency that lets only signed-in users pass.

        Parameters:
        - request: Request of the client.

        Returns:
        - UserDto: :class:`UserDto`.

        Raises:
        - AuthenticationError: If user is not authenticated.
        """
        user = getattr(request.state, "user", None)

        if not user:
            raise AuthenticationError("Invalid session")

        return user

    def one_of_permissions_required(
        self,
        permissions: List[PermissionEnum]
    ) -> Callable:
        """
        Creates a dependency that lets only users with at least one of the permissions pass.

        Parameters:
        - permissions: List of PermissionsEnum values representing the required permissions.

        Returns:
        - Callable: Dependency function.

        Raises:
        - AuthenticationError: If user is not authenticated.
        - PermissionsError: If user does not have required permissions.
        """
        async def dependency(request: Request) -> UserDto:
            """
            Checks the permissions of the user, see above.

            Parameters:
            - request: Request of the client.

            Returns:
            - None.

            Raises:
            - AuthenticationError: If the user is not signed in.
            - PermissionsError: If the user has none of the required permissions.
            """
            user = getattr(request.state, "user", None)

            if not user:
                raise AuthenticationError("Invalid session")

            if not any(permission in user.role.permissions for permission in permissions):
                raise PermissionsError("Not enough permissions")

            return user

        return dependency