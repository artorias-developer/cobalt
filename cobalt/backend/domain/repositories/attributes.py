#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Optional, List, Any

from domain.value_objects import Batch
from domain.entities import (
    AttributeEntity,
    AttributesPageEntity,
    AttributesGetPageEntity,
    AttributeCreateEntity,
    AttributeUpdateEntity
)


class AbstractAttributesRepository(ABC):
    """
    Storage of the attributes. The services depend on it and not on a database. Implemented by
    :class:`AttributesRepository`.
    """

    @abstractmethod
    async def get_page(
        self,
        server_id: int,
        entity: AttributesGetPageEntity,
        session: Optional[Any] = None
    ) -> AttributesPageEntity:
        """
        Gets one page of attributes.

        Parameters:
        - server_id: ID of the server.
        - entity: :class:`AttributesGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - AttributesPageEntity: :class:`AttributesPageEntity` with the rows and the total count.
        """
        ...

    @abstractmethod
    async def get_one_by_id(
        self,
        attribute_id: int,
        server_id: int,
        session: Optional[Any] = None
    ) -> Optional[AttributeEntity]:
        """
        Gets an attribute by the ID.

        Parameters:
        - attribute_id: ID of the attribute.
        - server_id: Server Attribute ID.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - AttributeEntity: :class:`AttributeEntity` that was found, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def create_one(
        self,
        server_id: int,
        entity: AttributeCreateEntity,
        session: Optional[Any] = None
    ) -> AttributeEntity:
        """
        Creates several attributes at once: all of them, or none.

        Parameters:
        - server_id: ID of the server.
        - entity: :class:`AttributeCreateEntity` with the values of the new attribute.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - AttributeEntity: :class:`AttributeEntity` that was created.

        Raises:
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def create_many(
        self,
        server_id: int,
        entities: Batch[AttributeCreateEntity],
        session: Optional[Any] = None
    ) -> List[AttributeEntity]:
        """
        Creates several attributes at once: all of them, or none.

        Parameters:
        - server_id: ID of the server.
        - entities: :class:`AttributeCreateEntity` objects.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`AttributeEntity` objects.

        Raises:
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(
        self,
        server_id: int,
        entity: AttributeUpdateEntity,
        session: Optional[Any] = None
    ) -> Optional[AttributeEntity]:
        """
        Updates an existing entity.

        Parameters:
        - server_id: ID of the server.
        - entity: :class:`AttributeUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - AttributeEntity: :class:`AttributeEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_many(
        self,
        server_id: int,
        entities: Batch[AttributeUpdateEntity],
        session: Optional[Any] = None
    ) -> List[AttributeEntity]:
        """
        Changes several attributes in one transaction.

        Parameters:
        - server_id: ID of the server.
        - entities: :class:`AttributeUpdateEntity` objects.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`AttributeEntity` objects.

        Raises:
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def delete_one(
        self,
        server_id: int,
        attribute_id: int,
        session: Optional[Any] = None
    ) -> Optional[AttributeEntity]:
        """
        Deletes an attribute.

        Parameters:
        - server_id: ID of the server.
        - attribute_id: ID of the attribute.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - AttributeEntity: :class:`AttributeEntity` that was deleted, or None if it does not exist.
        """
        ...

    @abstractmethod
    async def delete_many(
        self,
        server_id: int,
        attribute_ids: Batch[int],
        session: Optional[Any] = None
    ) -> List[AttributeEntity]:
        """
        Deletes several attributes in one transaction.

        Parameters:
        - server_id: ID of the server.
        - attribute_ids: IDs of the attributes.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`AttributeEntity` objects.
        """
        ...