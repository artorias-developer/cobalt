#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.value_objects import (
    ServerName,
    LoaderVersion,
    Search,
    PageNumber,
    PageLimit
)
from domain.entities import (
    ServerEntity,
    ServersPageEntity,
    ServersGetPageEntity,
    ServerCreateEntity,
    ServerUpdateEntity
)
from application.clients.containers.shared import ContainerStatus
from application.contracts.mappers import (
    AbstractServersServiceMapper,
    AbstractAttributesServiceMapper,
    AbstractGamesServiceMapper,
    AbstractLoadersServiceMapper
)
from application.dtos import (
    ServerDto,
    ServersPageDto,
    ServersGetPageDto,
    ServerCreateDto,
    ServerUpdateDto,
    ServerStatusDto
)


class ServersServiceMapper(AbstractServersServiceMapper):
    """
    Converts the servers between entities and DTOs.
    """
    attributes_mapper: AbstractAttributesServiceMapper
    games_mapper: AbstractGamesServiceMapper
    loaders_mapper: AbstractLoadersServiceMapper

    def __init__(
        self,
        attributes_mapper: AbstractAttributesServiceMapper,
        games_mapper: AbstractGamesServiceMapper,
        loaders_mapper: AbstractLoadersServiceMapper
    ):
        self.attributes_mapper = attributes_mapper
        self.games_mapper = games_mapper
        self.loaders_mapper = loaders_mapper
    
    def entity_to_dto(
        self,
        entity: ServerEntity
    ) -> ServerDto:
        """
        Converts :class:`ServerEntity` to :class:`ServerDto`.

        Parameters:
        - entity: :class:`ServerEntity`.

        Returns:
        - ServerDto: :class:`ServerDto` with the same data.
        """
        return ServerDto(
            id=entity.id,
            name=entity.name.value,
            version=entity.version.value,
            game=self.games_mapper.short_entity_to_dto(
                entity=entity.game
            ),
            loader=self.loaders_mapper.entity_to_dto(
                entity=entity.loader
            ),
            attributes=self.attributes_mapper.entities_to_dtos(
                entities=entity.attributes
            ),
            state=entity.state,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    def entities_to_dtos(
        self,
        entities: List[ServerEntity]
    ) -> List[ServerDto]:
        """
        Converts every :class:`ServerEntity` to :class:`ServerDto`.

        Parameters:
        - entities: :class:`ServerEntity` objects.

        Returns:
        - List: :class:`ServerDto` objects.
        """
        return [
            self.entity_to_dto(entity)
            for entity in entities
        ]

    def page_entity_to_dto(
        self,
        entity: ServersPageEntity
    ) -> ServersPageDto:
        """
        Converts :class:`ServersPageEntity` to :class:`ServersPageDto`.

        Parameters:
        - entity: :class:`ServersPageEntity`.

        Returns:
        - ServersPageDto: :class:`ServersPageDto` with the same data.
        """
        return ServersPageDto(
            servers=self.entities_to_dtos(
                entities=entity.servers
            ),
            total=entity.total,
            page=entity.page,
            pages=entity.pages
        )

    def status_dataclass_to_dto(
        self,
        dataclass: ContainerStatus
    ) -> ServerStatusDto:
        """
        Converts :class:`ContainerStatus` to :class:`ServerStatusDto`.

        Parameters:
        - dataclass: :class:`ContainerStatus` of the container.

        Returns:
        - ServerStatusDto: :class:`ServerStatusDto` with the same data.
        """
        return ServerStatusDto(
            running=dataclass.running,
            port=dataclass.port
        )

    def get_page_dto_to_entity(
        self,
        dto: ServersGetPageDto
    ) -> ServersGetPageEntity:
        """
        Converts :class:`ServersGetPageDto` to :class:`ServersGetPageEntity`.

        Parameters:
        - dto: :class:`ServersGetPageDto` with the page, search and sorting.

        Returns:
        - ServersGetPageEntity: :class:`ServersGetPageEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return ServersGetPageEntity(
            page=PageNumber(dto.page),
            search=Search(dto.search) if dto.search is not None else None,
            sort_field=dto.sort_field,
            sort_direction=dto.sort_direction,
            limit=PageLimit(dto.limit)
        )

    def create_dto_to_entity(
        self,
        dto: ServerCreateDto
    ) -> ServerCreateEntity:
        """
        Converts :class:`ServerCreateDto` to :class:`ServerCreateEntity`.

        Parameters:
        - dto: :class:`ServerCreateDto` with the values of the new server.

        Returns:
        - ServerCreateEntity: :class:`ServerCreateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return ServerCreateEntity(
            name=ServerName(dto.name),
            game_id=dto.game_id,
            loader_id=dto.loader_id,
            version=LoaderVersion(dto.version)
        )

    def update_dto_to_entity(
        self,
        server_id: int,
        dto: ServerUpdateDto
    ) -> ServerUpdateEntity:
        """
        Converts :class:`ServerUpdateDto` to :class:`ServerUpdateEntity`.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`ServerUpdateDto` with the changed values.

        Returns:
        - ServerUpdateEntity: :class:`ServerUpdateEntity` with the same data.

        Raises:
        - ValidationError: If a value is not valid.
        """
        return ServerUpdateEntity(
            id=server_id,
            name=ServerName(dto.name) if dto.name is not None else None,
            version=LoaderVersion(dto.version) if dto.version is not None else None,
            state=dto.state
        )
