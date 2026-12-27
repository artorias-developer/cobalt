#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any

from application.dtos import (
    AuthLoginDto,
    AuthUpdateCredentialsDto
)


class AbstractAuthRouterMapper(ABC):
    """
    Converts the authentication between DTOs and schemas of the API. Implemented by :class:`AuthRouterMapper`.
    """

    @abstractmethod
    def login_schema_to_dto(
        self,
        schema: Any
    ) -> AuthLoginDto:
        """
        Converts a schema to :class:`AuthLoginDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - AuthLoginDto: :class:`AuthLoginDto` with the same data.
        """
        ...

    @abstractmethod
    def change_credentials_schema_to_dto(
        self,
        schema: Any
    ) -> AuthUpdateCredentialsDto:
        """
        Converts a schema to :class:`AuthUpdateCredentialsDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - AuthUpdateCredentialsDto: :class:`AuthUpdateCredentialsDto` with the same data.
        """
        ...