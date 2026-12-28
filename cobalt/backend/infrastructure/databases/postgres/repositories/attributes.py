#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import NoReturn, Optional, List, cast

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from domain.exceptions import (
    NotFoundError,
    ConflictError,
    UnexpectedError
)
from domain.value_objects import Batch
from domain.entities import (
    AttributeEntity,
    AttributesPageEntity,
    AttributesGetPageEntity,
    AttributeCreateEntity,
    AttributeUpdateEntity
)
from domain.repositories import AbstractAttributesRepository
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.databases.mappers import AbstractAttributesRepositoryMapper
from infrastructure.databases.postgres.models import AttributeModel
from infrastructure.databases.postgres.repositories import BaseRepository
from infrastructure.databases.shared import (
    IntegrityCodesEnum,
    RepositoryOperationsEnum
)


class AttributesRepository(AbstractAttributesRepository, BaseRepository):
    """
    Repository of the 'servers_attributes' table, see :class:`AbstractAttributesRepository`.
    """
    attributes_mapper: AbstractAttributesRepositoryMapper
    logger: AbstractLogger

    def __init__(
        self,
        async_session: async_sessionmaker,
        attributes_mapper: AbstractAttributesRepositoryMapper,
        logger: AbstractLogger
    ):
        super().__init__(async_session)

        self.attributes_mapper = attributes_mapper
        self.logger = logger

    def _handle_integrity_error(
        self,
        e: IntegrityError,
        operation: RepositoryOperationsEnum
    ) -> NoReturn:
        """
        Turns an integrity error of Postgres into an error for the user. An unknown one is logged and hidden from the
        user.

        Parameters:
        - e: Error of the database.
        - operation: Operation that failed.

        Returns:
        - NoReturn: It always raises.

        Raises:
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        sqlstate = getattr(e.orig, "sqlstate", None)
        details = self.parse_asyncpg_detail_to_dict(e)

        if sqlstate == IntegrityCodesEnum.FOREIGN_KEY_VIOLATION:
            if operation == RepositoryOperationsEnum.CREATE:
                server_id = details.get("server_id")

                raise NotFoundError("Server {server_id} not found", server_id=server_id) from e

        if sqlstate == IntegrityCodesEnum.UNIQUE_VIOLATION:
            if operation in [
                RepositoryOperationsEnum.CREATE,
                RepositoryOperationsEnum.UPDATE
            ]:
                key = details.get("key")
                server_id = details.get("server_id")

                raise ConflictError(
                    'Attribute "{key}" already exists for server {server_id}',
                    key=key,
                    server_id=server_id
                ) from e

        self.logger.exception(f"Unhandled DB integrity error during {operation}:")
        raise UnexpectedError("Internal server error") from e

    async def get_page(
        self,
        server_id: int,
        entity: AttributesGetPageEntity,
        session: Optional[AsyncSession] = None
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
        async with self._get_session(session) as session:
            stmt = select(
                AttributeModel
            ).filter(
                AttributeModel.server_id == server_id
            )

            if entity.search:
                search = entity.search.value

                stmt = stmt.filter(
                    AttributeModel.key.icontains(search, autoescape=True) |
                    AttributeModel.value.icontains(search, autoescape=True)
                )

            if entity.sort_field:
                sort_col = getattr(AttributeModel, entity.sort_field)

                stmt = stmt.order_by(
                    sort_col.desc() if entity.sort_direction == "desc" else sort_col.asc()
                )

            stmt = stmt.order_by(
                AttributeModel.id.asc()
            )

            records, total, page, pages = await self.paginate(
                session=session,
                stmt=stmt,
                page=entity.page.value,
                limit=entity.limit.value
            )

            records = cast(List[AttributeModel], records)

            attributes = self.attributes_mapper.models_to_entities(
                models=records
            )

            return AttributesPageEntity(
                attributes=attributes,
                total=total,
                page=page,
                pages=pages
            )

    async def get_one_by_id(
        self,
        attribute_id: int,
        server_id: int,
        session: Optional[AsyncSession] = None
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
        async with self._get_session(session) as session:
            stmt = select(
                AttributeModel
            ).filter(
                AttributeModel.id == attribute_id,
                AttributeModel.server_id == server_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.attributes_mapper.model_to_entity(
                model=record
            )

    async def create_one(
        self,
        server_id: int,
        entity: AttributeCreateEntity,
        session: Optional[AsyncSession] = None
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
        session_provided = session is not None

        async with self._get_session(session) as session:
            record = self.attributes_mapper.create_entity_to_model(
                server_id=server_id,
                entity=entity
            )

            try:
                session.add(record)

                if session_provided:
                    await session.flush()
                else:
                    await session.commit()

            except IntegrityError as e:
                if not session_provided:
                    await session.rollback()

                self._handle_integrity_error(
                    e=e,
                    operation=RepositoryOperationsEnum.CREATE
                )

            return self.attributes_mapper.model_to_entity(
                model=record
            )

    async def create_many(
        self,
        server_id: int,
        entities: Batch[AttributeCreateEntity],
        session: Optional[AsyncSession] = None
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
        session_provided = session is not None

        async with self._get_session(session) as session:
            records = self.attributes_mapper.create_entities_to_models(
                server_id=server_id,
                entities=entities.value
            )

            try:
                session.add_all(records)

                if session_provided:
                    await session.flush()
                else:
                    await session.commit()

            except IntegrityError as e:
                if not session_provided:
                    await session.rollback()

                self._handle_integrity_error(
                    e=e,
                    operation=RepositoryOperationsEnum.CREATE
                )

            return self.attributes_mapper.models_to_entities(
                models=records
            )

    async def update_one(
        self,
        server_id: int,
        entity: AttributeUpdateEntity,
        session: Optional[AsyncSession] = None
    ) -> Optional[AttributeEntity]:
        """
        Changes an attribute.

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
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                AttributeModel
            ).filter(
                AttributeModel.id == entity.id,
                AttributeModel.server_id == server_id
            )

            try:
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                record = self.attributes_mapper.update_entity_to_model(
                    model=record,
                    entity=entity
                )

                if session_provided:
                    await session.flush()
                else:
                    await session.commit()

            except IntegrityError as e:
                if not session_provided:
                    await session.rollback()

                self._handle_integrity_error(
                    e=e,
                    operation=RepositoryOperationsEnum.UPDATE
                )

            return self.attributes_mapper.model_to_entity(
                model=record
            )

    async def update_many(
        self,
        server_id: int,
        entities: Batch[AttributeUpdateEntity],
        session: Optional[AsyncSession] = None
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
        session_provided = session is not None

        async with self._get_session(session) as session:
            attribute_ids = [
                attr.id
                for attr in entities.value
            ]

            stmt = select(
                AttributeModel
            ).filter(
                AttributeModel.id.in_(attribute_ids),
                AttributeModel.server_id == server_id
            )


            try:
                result = await session.execute(stmt)
                records = cast(List[AttributeModel], result.scalars().all())

                records = self.attributes_mapper.update_entities_to_models(
                    models=records,
                    entities=entities.value
                )

                if session_provided:
                    await session.flush()
                else:
                    await session.commit()

            except IntegrityError as e:
                if not session_provided:
                    await session.rollback()

                self._handle_integrity_error(
                    e=e,
                    operation=RepositoryOperationsEnum.UPDATE
                )

            return self.attributes_mapper.models_to_entities(
                models=records
            )

    async def delete_one(
        self,
        server_id: int,
        attribute_id: int,
        session: Optional[AsyncSession] = None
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
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = delete(
                AttributeModel
            ).where(
                AttributeModel.id == attribute_id,
                AttributeModel.server_id == server_id
            ).returning(
                AttributeModel
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            if not session_provided:
                await session.commit()

            return self.attributes_mapper.model_to_entity(
                model=record
            )

    async def delete_many(
        self,
        server_id: int,
        attribute_ids: Batch[int],
        session: Optional[AsyncSession] = None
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
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = delete(
                AttributeModel
            ).where(
                AttributeModel.id.in_(attribute_ids.value),
                AttributeModel.server_id == server_id
            ).returning(
                AttributeModel
            )

            result = await session.execute(stmt)
            records = cast(List[AttributeModel], result.scalars().all())

            if not session_provided:
                await session.commit()

            return self.attributes_mapper.models_to_entities(
                models=records
            )