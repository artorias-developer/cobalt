#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from application.dtos import (
    ServerDto,
    ServersGetPageDto,
    ServersPageDto,
    ServerCreateDto,
    ServerUpdateDto,
    ServerUpgradeDto,
    ServerExecuteDto,
    ServerStatusDto
)


class AbstractServersRouterMapper(ABC):
    """
    Converts the servers between DTOs and schemas of the API. Implemented by :class:`ServersRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: ServerDto
    ) -> Any:
        """
        Converts :class:`ServerDto` to a schema of the response.

        Parameters:
        - dto: :class:`ServerDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[ServerDto]
    ) -> List[Any]:
        """
        Converts several :class:`ServerDto` to schemas of the response.

        Parameters:
        - dtos: :class:`ServerDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...

    @abstractmethod
    def page_dto_to_schema(
        self,
        dto: ServersPageDto
    ) -> Any:
        """
        Converts :class:`ServersPageDto` to a schema of the response.

        Parameters:
        - dto: :class:`ServersPageDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def status_dto_to_schema(
        self,
        dto: ServerStatusDto
    ) -> Any:
        """
        Converts :class:`ServerStatusDto` to a schema of the response.

        Parameters:
        - dto: :class:`ServerStatusDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def get_page_schema_to_dto(
        self,
        schema: Any
    ) -> ServersGetPageDto:
        """
        Converts a schema to :class:`ServersGetPageDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - ServersGetPageDto: :class:`ServersGetPageDto` with the same data.
        """
        ...

    @abstractmethod
    def create_schema_to_dto(
        self,
        schema: Any
    ) -> ServerCreateDto:
        """
        Converts a schema to :class:`ServerCreateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - ServerCreateDto: :class:`ServerCreateDto` with the same data.
        """
        ...

    @abstractmethod
    def update_schema_to_dto(
        self,
        schema: Any
    ) -> ServerUpdateDto:
        """
        Converts a schema to :class:`ServerUpdateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - ServerUpdateDto: :class:`ServerUpdateDto` with the same data.
        """
        ...

    @abstractmethod
    def upgrade_schema_to_dto(
        self,
        schema: Any
    ) -> ServerUpgradeDto:
        """
        Converts a schema to :class:`ServerUpgradeDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - ServerUpgradeDto: :class:`ServerUpgradeDto` with the same data.
        """
        ...

    @abstractmethod
    def execute_schema_to_dto(
        self,
        schema: Any
    ) -> ServerExecuteDto:
        """
        Converts a schema to :class:`ServerExecuteDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - ServerExecuteDto: :class:`ServerExecuteDto` with the same data.
        """
        ...
