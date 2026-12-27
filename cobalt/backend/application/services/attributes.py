#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from domain.exceptions import (
    NotFoundError,
    ValidationError
)
from domain.value_objects import Batch
from domain.repositories import AbstractAttributesRepository
from application.contracts.clients import AbstractCacheClient
from application.contracts.services import AbstractAttributesService
from application.contracts.mappers import AbstractAttributesServiceMapper
from application.clients.caches.shared import CacheConstants
from application.dtos import (
    AttributeDto,
    AttributesGetPageDto,
    AttributesPageDto,
    AttributeCreateDto,
    AttributeUpdateDto
)


class AttributesService(AbstractAttributesService):
    """
    Attributes with a cache in front of the database, see :class:`AbstractAttributesService`.
    """
    cache_client: AbstractCacheClient
    attributes_repository: AbstractAttributesRepository
    attributes_mapper: AbstractAttributesServiceMapper

    def __init__(
        self,
        cache_client: AbstractCacheClient,
        attributes_repository: AbstractAttributesRepository,
        attributes_mapper: AbstractAttributesServiceMapper
    ):
        self.cache_client = cache_client
        self.attributes_repository = attributes_repository
        self.attributes_mapper = attributes_mapper

    def _get_attribute_tags(
        self,
        attribute: AttributeDto
    ) -> List[str]:
        """
        Returns the cache tags of an attribute: its server's (dropped when the server is deleted).

        Parameters:
        - attribute: :class:`AttributeDto`.

        Returns:
        - List[str]: Tag keys.
        """
        return [
            self.cache_client.format_key(
                template=CacheConstants.ATTRIBUTES_SERVER_TAG_KEY,
                server_id=attribute.server_id
            )
        ]

    async def _invalidate_attributes(
        self,
        server_id: int,
        attribute_ids: List[int]
    ) -> None:
        """
        Drops the cached attributes, all attributes pages of the server and the cached server that embeds its attributes
        (with all servers pages).

        Parameters:
        - server_id: ID of the server.
        - attribute_ids: IDs of the attributes.

        Returns:
        - None.
        """
        await self.cache_client.invalidate(
            keys=[
                self.cache_client.format_key(
                    template=CacheConstants.SERVERS_ITEM_BY_ID_KEY,
                    server_id=server_id
                ),
                *(
                    self.cache_client.format_key(
                        template=CacheConstants.ATTRIBUTES_ITEM_BY_ID_KEY,
                        server_id=server_id,
                        attribute_id=attribute_id
                    )
                    for attribute_id in attribute_ids
                )
            ],
            version_keys=[
                self.cache_client.format_key(
                    template=CacheConstants.ATTRIBUTES_VERSION_KEY,
                    server_id=server_id
                ),
                CacheConstants.SERVERS_VERSION_KEY
            ]
        )

    async def get_page(
        self,
        server_id: int,
        dto: AttributesGetPageDto
    ) -> AttributesPageDto:
        """
        Gets one page of the attributes of a server, from the cache if it is there.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`AttributesGetPageDto` with the page, search and sorting.

        Returns:
        - AttributesPageDto: :class:`AttributesPageDto` with the rows and the total count.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        cache_entry = await self.cache_client.get_page(
            key_template=CacheConstants.ATTRIBUTES_PAGE_KEY,
            key_values={
                "server_id": server_id,
                "page": dto.page,
                "search": dto.search,
                "sort_field": dto.sort_field,
                "sort_direction": dto.sort_direction,
                "limit": dto.limit
            },
            version_key=self.cache_client.format_key(
                template=CacheConstants.ATTRIBUTES_VERSION_KEY,
                server_id=server_id
            ),
            dto_type=AttributesPageDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        mapped_entity = self.attributes_mapper.get_page_dto_to_entity(
            dto=dto
        )

        received_entity = await self.attributes_repository.get_page(
            server_id=server_id,
            entity=mapped_entity
        )

        if not received_entity.attributes:
            raise NotFoundError("Server or attributes not found")

        mapped_dto = self.attributes_mapper.page_entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_page(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR
        )

        return mapped_dto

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
        cache_entry = await self.cache_client.get_item(
            key=self.cache_client.format_key(
                template=CacheConstants.ATTRIBUTES_ITEM_BY_ID_KEY,
                server_id=server_id,
                attribute_id=attribute_id
            ),
            version_key=self.cache_client.format_key(
                template=CacheConstants.ATTRIBUTES_VERSION_KEY,
                server_id=server_id
            ),
            dto_type=AttributeDto
        )

        if cache_entry.value is not None:
            return cache_entry.value

        received_entity = await self.attributes_repository.get_one_by_id(
            server_id=server_id,
            attribute_id=attribute_id
        )

        if not received_entity:
            raise NotFoundError(
                "Server {server_id} or attribute {attribute_id} not found",
                server_id=server_id,
                attribute_id=attribute_id
            )

        mapped_dto = self.attributes_mapper.entity_to_dto(
            entity=received_entity
        )

        await self.cache_client.set_item(
            entry=cache_entry,
            value=mapped_dto,
            expire=CacheConstants.EXPIRATION_1_HOUR,
            tags=self._get_attribute_tags(
                attribute=mapped_dto
            )
        )

        return mapped_dto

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
        mapped_entity = self.attributes_mapper.create_dto_to_entity(
            dto=dto
        )

        created_entity = await self.attributes_repository.create_one(
            server_id=server_id,
            entity=mapped_entity
        )

        await self._invalidate_attributes(
            server_id=server_id,
            attribute_ids=[]
        )

        return self.attributes_mapper.entity_to_dto(
            entity=created_entity
        )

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
        mapped_entities = self.attributes_mapper.create_dtos_to_entities(
            dtos=dtos
        )

        created_entities = await self.attributes_repository.create_many(
            server_id=server_id,
            entities=mapped_entities
        )

        await self._invalidate_attributes(
            server_id=server_id,
            attribute_ids=[]
        )

        return self.attributes_mapper.entities_to_dtos(
            entities=created_entities
        )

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
        if dto.key is None and dto.value is None:
            raise ValidationError("At least one field (key or value) must be provided")

        mapped_entity = self.attributes_mapper.update_dto_to_entity(
            dto=dto
        )

        updated_entity = await self.attributes_repository.update_one(
            server_id=server_id,
            entity=mapped_entity
        )

        if not updated_entity:
            raise NotFoundError("Server or attribute not found")

        await self._invalidate_attributes(
            server_id=server_id,
            attribute_ids=[updated_entity.id]
        )

        return self.attributes_mapper.entity_to_dto(
            entity=updated_entity
        )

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
        mapped_entities = self.attributes_mapper.update_dtos_to_entities(
            dtos=dtos
        )

        updated_entities = await self.attributes_repository.update_many(
            server_id=server_id,
            entities=mapped_entities
        )

        if not updated_entities:
            raise NotFoundError("Server or attributes not found")

        await self._invalidate_attributes(
            server_id=server_id,
            attribute_ids=[entity.id for entity in updated_entities]
        )

        return self.attributes_mapper.entities_to_dtos(
            entities=updated_entities
        )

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
        deleted_entity = await self.attributes_repository.delete_one(
            server_id=server_id,
            attribute_id=attribute_id
        )

        if not deleted_entity:
            raise NotFoundError("Server or attribute not found")

        await self._invalidate_attributes(
            server_id=server_id,
            attribute_ids=[deleted_entity.id]
        )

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
        deleted_entities = await self.attributes_repository.delete_many(
            server_id=server_id,
            attribute_ids=Batch(attribute_ids)
        )

        if not deleted_entities:
            raise NotFoundError("Server or attributes not found")

        await self._invalidate_attributes(
            server_id=server_id,
            attribute_ids=[entity.id for entity in deleted_entities]
        )
