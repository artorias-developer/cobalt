#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import NoReturn, Optional, cast, List

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from domain.exceptions import (
    UnexpectedError,
    ConflictError
)
from domain.value_objects import Batch
from domain.entities import (
    RoleEntity,
    RolesPageEntity,
    RolesGetPageEntity,
    RoleCreateEntity,
    RoleUpdateEntity
)
from domain.repositories import AbstractRolesRepository
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.databases.mappers import AbstractRolesRepositoryMapper
from infrastructure.databases.postgres.models import RoleModel
from infrastructure.databases.postgres.repositories import BaseRepository
from infrastructure.databases.shared import (
    IntegrityCodesEnum,
    RepositoryOperationsEnum
)


class RolesRepository(AbstractRolesRepository, BaseRepository):
    """
    Repository of the 'users_roles' table, see :class:`AbstractRolesRepository`.
    """
    roles_mapper: AbstractRolesRepositoryMapper
    logger: AbstractLogger

    def __init__(
        self,
        async_session: async_sessionmaker,
        roles_mapper: AbstractRolesRepositoryMapper,
        logger: AbstractLogger
    ):
        super().__init__(async_session)

        self.roles_mapper = roles_mapper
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
        - ConflictError: If the name is taken by another role, or if a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        sqlstate = getattr(e.orig, "sqlstate", None)
        details = self.parse_asyncpg_detail_to_dict(e)

        if sqlstate == IntegrityCodesEnum.UNIQUE_VIOLATION:
            if operation in [
                RepositoryOperationsEnum.CREATE,
                RepositoryOperationsEnum.UPDATE
            ]:
                role_name = details.get("name")

                raise ConflictError('Role "{role_name}" already exists', role_name=role_name) from e

        if sqlstate == IntegrityCodesEnum.FOREIGN_KEY_VIOLATION:
            if operation == RepositoryOperationsEnum.DELETE:
                role_id = details.get("id")

                raise ConflictError("Role {role_id} is still assigned to users", role_id=role_id) from e

        self.logger.exception(f"Unhandled DB integrity error during {operation}:")
        raise UnexpectedError("Internal server error") from e

    async def get_page(
        self,
        entity: RolesGetPageEntity,
        session: Optional[AsyncSession] = None
    ) -> RolesPageEntity:
        """
        Gets one page of roles.

        Parameters:
        - entity: :class:`RolesGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RolesPageEntity: :class:`RolesPageEntity` with the rows and the total count.
        """
        async with self._get_session(session) as session:
            stmt = select(RoleModel)

            if entity.search:
                search = entity.search.value
                stmt = stmt.filter(RoleModel.name.icontains(search, autoescape=True))

            if entity.sort_field:
                sort_col = getattr(RoleModel, entity.sort_field)

                stmt = stmt.order_by(
                    sort_col.desc() if entity.sort_direction == "desc" else sort_col.asc()
                )

            stmt = stmt.order_by(
                RoleModel.id.asc()
            )

            records, total, page, pages = await self.paginate(
                session=session,
                stmt=stmt,
                page=entity.page.value,
                limit=entity.limit.value
            )

            records = cast(List[RoleModel], records)

            roles = self.roles_mapper.models_to_entities(
                models=records
            )

            return RolesPageEntity(
                roles=roles,
                total=total,
                page=page,
                pages=pages
            )

    async def get_one_by_id(
        self,
        role_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[RoleEntity]:
        """
        Gets a role by the ID.

        Parameters:
        - role_id: ID of the role.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                RoleModel
            ).filter(
                RoleModel.id == role_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.roles_mapper.model_to_entity(
                model=record
            )

    async def create_one(
        self,
        entity: RoleCreateEntity,
        session: Optional[AsyncSession] = None
    ) -> RoleEntity:
        """
        Creates a role.

        Parameters:
        - entity: :class:`RoleCreateEntity` with the values of the new role.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` that was created.

        Raises:
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            record = self.roles_mapper.create_entity_to_model(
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

            return self.roles_mapper.model_to_entity(
                model=record
            )

    async def update_one(
        self,
        entity: RoleUpdateEntity,
        session: Optional[AsyncSession] = None
    ) -> Optional[RoleEntity]:
        """
        Changes a role.

        Parameters:
        - entity: :class:`RoleUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If the name is taken by another role.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                RoleModel
            ).filter(
                RoleModel.id == entity.id
            )

            try:
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                record = self.roles_mapper.update_entity_to_model(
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

            return self.roles_mapper.model_to_entity(
                model=record
            )

    async def delete_one(
        self,
        role_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[RoleEntity]:
        """
        Deletes a role.

        Parameters:
        - role_id: ID of the role.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - RoleEntity: :class:`RoleEntity` that was deleted, or None if it does not exist.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = delete(
                RoleModel
            ).where(
                RoleModel.id == role_id
            ).returning(
                RoleModel
            )

            try:
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                if session_provided:
                    await session.flush()
                else:
                    await session.commit()

            except IntegrityError as e:
                if not session_provided:
                    await session.rollback()

                self._handle_integrity_error(
                    e=e,
                    operation=RepositoryOperationsEnum.DELETE
                )

            return self.roles_mapper.model_to_entity(
                model=record
            )

    async def delete_many(
        self,
        role_ids: Batch[int],
        session: Optional[AsyncSession] = None
    ) -> List[RoleEntity]:
        """
        Deletes several roles with one statement. IDs that do not exist are skipped.

        Parameters:
        - role_ids: IDs of the roles.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`RoleEntity` objects.

        Raises:
        - ConflictError: If a role is still assigned to users.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = delete(
                RoleModel
            ).where(
                RoleModel.id.in_(role_ids.value)
            ).returning(
                RoleModel
            )

            try:
                result = await session.execute(stmt)
                records = cast(List[RoleModel], result.scalars().all())

                if session_provided:
                    await session.flush()
                else:
                    await session.commit()

            except IntegrityError as e:
                if not session_provided:
                    await session.rollback()

                self._handle_integrity_error(
                    e=e,
                    operation=RepositoryOperationsEnum.DELETE
                )

            return self.roles_mapper.models_to_entities(
                models=records
            )