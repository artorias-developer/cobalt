#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, List

from application.dtos import LoaderDto


class AbstractLoadersRouterMapper(ABC):
    """
    Converts the loaders between DTOs and schemas of the API. Implemented by :class:`LoadersRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: LoaderDto
    ) -> Any:
        """
        Converts :class:`LoaderDto` to a schema of the response.

        Parameters:
        - dto: :class:`LoaderDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def dtos_to_schemas(
        self,
        dtos: List[LoaderDto]
    ) -> List[Any]:
        """
        Converts several :class:`LoaderDto` to schemas of the response.

        Parameters:
        - dtos: :class:`LoaderDto` objects.

        Returns:
        - List: Schemas of the response.
        """
        ...

    @abstractmethod
    def dto_to_short_schema(
        self,
        dto: LoaderDto
    ) -> Any:
        """
        Converts :class:`LoaderDto` object to short schema object.

        Parameters:
        - dto: :class:`LoaderDto`.

        Returns:
        - Any: Server schema object.
        """
        ...
