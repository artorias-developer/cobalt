#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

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
from presentation.contracts.http.mappers import (
    AbstractServersRouterMapper,
    AbstractAttributesRouterMapper,
    AbstractGamesRouterMapper,
    AbstractLoadersRouterMapper
)
from presentation.http.fastapi.v1.schemas import (
    ServerSchema,
    ServersGetPageSchema,
    ServersPageSchema,
    ServerCreateSchema,
    ServerUpdateSchema,
    ServerUpgradeSchema,
    ServerExecuteSchema,
    ServerStatusSchema
)


class ServersRouterMapper(AbstractServersRouterMapper):
    """
    Converts the servers between DTOs and schemas of the API.
    """
    attributes_mapper: AbstractAttributesRouterMapper
    games_mapper: AbstractGamesRouterMapper
    loaders_mapper: AbstractLoadersRouterMapper

    def __init__(
        self,
        attributes_mapper: AbstractAttributesRouterMapper,
        games_mapper: AbstractGamesRouterMapper,
        loaders_mapper: AbstractLoadersRouterMapper
    ):
        self.attributes_mapper = attributes_mapper
        self.games_mapper = games_mapper
        self.loaders_mapper = loaders_mapper

    def dto_to_schema(
        self,
        dto: ServerDto
    ) -> ServerSchema:
        """
        Converts :class:`ServerDto` to :class:`ServerSchema`.

        Parameters:
        - dto: :class:`ServerDto`.

        Returns:
        - ServerSchema: :class:`ServerSchema` with the same data.
        """
        return ServerSchema(
            id=dto.id,
            name=dto.name,
            version=dto.version,
            game=self.games_mapper.dto_to_short_schema(
                dto=dto.game
            ),
            loader=self.loaders_mapper.dto_to_short_schema(
                dto=dto.loader
            ),
            attributes=self.attributes_mapper.dtos_to_schemas(
                dtos=dto.attributes
            ),
            state=dto.state,
            created_at=dto.created_at,
            updated_at=dto.updated_at
        )

    def dtos_to_schemas(
        self,
        dtos: List[ServerDto]
    ) -> List[ServerSchema]:
        """
        Converts every :class:`ServerDto` to :class:`ServerSchema`.

        Parameters:
        - dtos: :class:`ServerDto` objects.

        Returns:
        - List: :class:`ServerSchema` objects.
        """
        return [
            self.dto_to_schema(dto)
            for dto in dtos
        ]

    def page_dto_to_schema(
        self,
        dto: ServersPageDto
    ) -> ServersPageSchema:
        """
        Converts :class:`ServersPageDto` to :class:`ServersPageSchema`.

        Parameters:
        - dto: :class:`ServersPageDto`.

        Returns:
        - ServersPageSchema: :class:`ServersPageSchema` with the same data.
        """
        return ServersPageSchema(
            servers=self.dtos_to_schemas(
                dtos=dto.servers
            ),
            total=dto.total,
            page=dto.page,
            pages=dto.pages
        )

    def status_dto_to_schema(
        self,
        dto: ServerStatusDto
    ) -> ServerStatusSchema:
        """
        Converts :class:`ServerStatusDto` to :class:`ServerStatusSchema`.

        Parameters:
        - dto: :class:`ServerStatusDto`.

        Returns:
        - ServerStatusSchema: :class:`ServerStatusSchema` with the same data.
        """
        return ServerStatusSchema(
            running=dto.running,
            port=dto.port
        )

    def get_page_schema_to_dto(
        self,
        schema: ServersGetPageSchema
    ) -> ServersGetPageDto:
        """
        Converts :class:`ServersGetPageSchema` to :class:`ServersGetPageDto`.

        Parameters:
        - schema: :class:`ServersGetPageSchema` with the page, search and sorting.

        Returns:
        - ServersGetPageDto: :class:`ServersGetPageDto` with the same data.
        """
        return ServersGetPageDto(
            page=schema.page,
            search=schema.search,
            sort_field=schema.sort_field,
            sort_direction=schema.sort_direction,
            limit=schema.limit
        )

    def create_schema_to_dto(
        self,
        schema: ServerCreateSchema
    ) -> ServerCreateDto:
        """
        Converts :class:`ServerCreateSchema` to :class:`ServerCreateDto`.

        Parameters:
        - schema: :class:`ServerCreateSchema` with the values of the new server.

        Returns:
        - ServerCreateDto: :class:`ServerCreateDto` with the same data.
        """
        return ServerCreateDto(
            name=schema.name,
            game_id=schema.game_id,
            loader_id=schema.loader_id,
            version=schema.version
        )

    def update_schema_to_dto(
        self,
        schema: ServerUpdateSchema
    ) -> ServerUpdateDto:
        """
        Converts :class:`ServerUpdateSchema` to :class:`ServerUpdateDto`.

        Parameters:
        - schema: :class:`ServerUpdateSchema` with the changed values.

        Returns:
        - ServerUpdateDto: :class:`ServerUpdateDto` with the same data.
        """
        return ServerUpdateDto(
            name=schema.name
        )

    def upgrade_schema_to_dto(
        self,
        schema: ServerUpgradeSchema
    ) -> ServerUpgradeDto:
        """
        Converts :class:`ServerUpgradeSchema` to :class:`ServerUpgradeDto`.

        Parameters:
        - schema: :class:`ServerUpgradeSchema`.

        Returns:
        - ServerUpgradeDto: :class:`ServerUpgradeDto` with the same data.
        """
        return ServerUpgradeDto(
            version=schema.version
        )

    def execute_schema_to_dto(
        self,
        schema: ServerExecuteSchema
    ) -> ServerExecuteDto:
        """
        Converts :class:`ServerExecuteSchema` to :class:`ServerExecuteDto`.

        Parameters:
        - schema: :class:`ServerExecuteSchema`.

        Returns:
        - ServerExecuteDto: :class:`ServerExecuteDto` with the same data.
        """
        return ServerExecuteDto(
            command=schema.command
        )
