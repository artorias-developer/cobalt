#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from application.dtos import (
    AttributeDto,
    AttributesGetPageDto,
    AttributesPageDto,
    AttributeCreateDto,
    AttributeUpdateDto
)


class AbstractAttributesRouterMapper(ABC):
    """
    Converts the attributes between DTOs and schemas of the API. Implemented by :class:`AttributesRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: AttributeDto
    ) -> Any:
        """
        Converts :class:`AttributeDto` to a schema of the response.

        Parameters:
        - dto: :class:`AttributeDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[AttributeDto]
    ) -> List[Any]:
        """
        Converts several :class:`AttributeDto` to schemas of the response.

        Parameters:
        - dtos: :class:`AttributeDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...

    @abstractmethod
    def page_dto_to_schema(
        self,
        dto: AttributesPageDto
    ) -> Any:
        """
        Converts :class:`AttributesPageDto` to a schema of the response.

        Parameters:
        - dto: :class:`AttributesPageDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def get_page_schema_to_dto(
        self,
        schema: Any
    ) -> AttributesGetPageDto:
        """
        Converts a schema to :class:`AttributesGetPageDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - AttributesGetPageDto: :class:`AttributesGetPageDto` with the same data.
        """
        ...

    @abstractmethod
    def create_schema_to_dto(
        self,
        schema: Any
    ) -> AttributeCreateDto:
        """
        Converts a schema to :class:`AttributeCreateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - AttributeCreateDto: :class:`AttributeCreateDto` with the same data.
        """
        ...

    @abstractmethod
    def create_schemas_to_dtos(
        self,
        schemas: List[Any]
    ) -> List[AttributeCreateDto]:
        """
        Converts several schemas to :class:`AttributeCreateDto`.

        Parameters:
        - schemas: Validated data of the request.

        Returns:
        - List: :class:`AttributeCreateDto` objects.
        """
        ...

    @abstractmethod
    def update_schema_to_dto(
        self,
        attribute_id: int,
        schema: Any
    ) -> AttributeUpdateDto:
        """
        Converts a schema to :class:`AttributeUpdateDto`.

        Parameters:
        - attribute_id: ID of the attribute.
        - schema: Validated data of the request.

        Returns:
        - AttributeUpdateDto: :class:`AttributeUpdateDto` with the same data.
        """
        ...

    @abstractmethod
    def update_schemas_to_dtos(
        self,
        schemas: List[Any]
    ) -> List[AttributeUpdateDto]:
        """
        Converts several schemas to :class:`AttributeUpdateDto`.

        Parameters:
        - schemas: Validated data of the request.

        Returns:
        - List: :class:`AttributeUpdateDto` objects.
        """
        ...
