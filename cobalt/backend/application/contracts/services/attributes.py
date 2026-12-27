#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import List

from application.dtos import (
    AttributeDto,
    AttributesGetPageDto,
    AttributesPageDto,
    AttributeCreateDto,
    AttributeUpdateDto
)


class AbstractAttributesService(ABC):
    """
    Extra values of the servers, such as a port or a password, saved by the game modules. Implemented by
    :class:`AttributesService`.
    """

    @abstractmethod
    async def get_page(
        self,
        server_id: int,
        dto: AttributesGetPageDto
    ) -> AttributesPageDto:
        """
        Gets one page of attributes.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`AttributesGetPageDto` with the page, search and sorting.

        Returns:
        - AttributesPageDto: :class:`AttributesPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        server_id: int,
        attribute_id: int
    ) -> AttributeDto:
        """
        Gets an attribute by the ID.

        Parameters:
        - server_id: ID of the server.
        - attribute_id: ID of the attribute.

        Returns:
        - AttributeDto: :class:`AttributeDto` that was found.

        Raises:
        - NotFoundError: If the server or the attribute does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        server_id: int,
        dto: AttributeCreateDto
    ) -> AttributeDto:
        """
        Creates an attribute.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`AttributeCreateDto` with the values of the new attribute.

        Returns:
        - AttributeDto: :class:`AttributeDto` that was created.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def create_many(
        self,
        server_id: int,
        dtos: List[AttributeCreateDto]
    ) -> List[AttributeDto]:
        """
        Creates several attributes at once: all of them, or none.

        Parameters:
        - server_id: ID of the server.
        - dtos: :class:`AttributeCreateDto` objects.

        Returns:
        - List: :class:`AttributeDto` objects.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        server_id: int,
        dto: AttributeUpdateDto
    ) -> AttributeDto:
        """
        Changes an attribute.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`AttributeUpdateDto` with the changed values.

        Returns:
        - AttributeDto: :class:`AttributeDto` after the change.

        Raises:
        - ValidationError: If neither a key nor a value is given, or if a value is not valid.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server or the attribute does not exist.
        """
        ...

    @abstractmethod
    async def update_many(
        self,
        server_id: int,
        dtos: List[AttributeUpdateDto]
    ) -> List[AttributeDto]:
        """
        Changes several attributes in one transaction.

        Parameters:
        - server_id: ID of the server.
        - dtos: :class:`AttributeUpdateDto` objects.

        Returns:
        - List: :class:`AttributeDto` objects.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server or an attribute does not exist.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        server_id: int,
        attribute_id: int
    ) -> None:
        """
        Deletes an attribute.

        Parameters:
        - server_id: ID of the server.
        - attribute_id: ID of the attribute.

        Returns:
        - None.

        Raises:
        - NotFoundError: If the server or the attribute does not exist.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        server_id: int,
        attribute_ids: List[int]
    ) -> None:
        """
        Deletes several attributes in one transaction.

        Parameters:
        - server_id: ID of the server.
        - attribute_ids: IDs of the attributes.

        Returns:
        - None.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If the server or an attribute does not exist.
        """
        ...