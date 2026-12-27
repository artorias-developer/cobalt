#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.dtos import (
    AuthLoginDto,
    AuthUpdateCredentialsDto
)
from presentation.contracts.http.mappers import AbstractAuthRouterMapper
from presentation.http.fastapi.v1.schemas import (
    AuthLoginSchema,
    AuthChangeCredentialsSchema
)


class AuthRouterMapper(AbstractAuthRouterMapper):
    """
    Converts the authentication between DTOs and schemas of the API.
    """

    def login_schema_to_dto(
        self,
        schema: AuthLoginSchema
    ) -> AuthLoginDto:
        """
        Converts :class:`AuthLoginSchema` to :class:`AuthLoginDto`.

        Parameters:
        - schema: :class:`AuthLoginSchema`.

        Returns:
        - AuthLoginDto: :class:`AuthLoginDto` with the same data.
        """
        return AuthLoginDto(
            login=schema.login,
            password=schema.password
        )

    def change_credentials_schema_to_dto(
        self,
        schema: AuthChangeCredentialsSchema
    ) -> AuthUpdateCredentialsDto:
        """
        Converts :class:`AuthChangeCredentialsSchema` to :class:`AuthUpdateCredentialsDto`.

        Parameters:
        - schema: :class:`AuthChangeCredentialsSchema`.

        Returns:
        - AuthUpdateCredentialsDto: :class:`AuthUpdateCredentialsDto` with the same data.
        """
        return AuthUpdateCredentialsDto(
            login=schema.login,
            old_password=schema.old_password,
            new_password=schema.new_password
        )