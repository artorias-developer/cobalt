#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import List

from domain.entities import (
    ServerEntity,
    ServersPageEntity,
    ServersGetPageEntity,
    ServerCreateEntity,
    ServerUpdateEntity
)
from application.clients.containers.shared import ContainerStatus
from application.dtos import (
    ServerDto,
    ServersPageDto,
    ServersGetPageDto,
    ServerCreateDto,
    ServerUpdateDto,
    ServerStatusDto
)


class AbstractServersServiceMapper(ABC):
    """
    Converts the servers between entities and DTOs. Implemented by :class:`ServersServiceMapper`.
    """

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
    def status_dataclass_to_dto(
        self,
        dataclass: ContainerStatus
    ) -> ServerStatusDto:
        """
        Converts :class:`ContainerStatus` to :class:`ServerStatusDto`.

        Parameters:
        - dataclass: :class:`ContainerStatus`.

        Returns:
        - ServerStatusDto: :class:`ServerStatusDto` with the same data.
        """
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...

    @abstractmethod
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
        ...
