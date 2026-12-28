#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import NoReturn, Optional, List, cast

from sqlalchemy import select, delete
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from domain.exceptions import (
    NotFoundError,
    ConflictError,
    UnexpectedError
)
from domain.value_objects import Batch
from domain.entities import (
    UserEntity,
    UsersPageEntity,
    UsersGetPageEntity,
    UserCreateEntity,
    UserUpdateEntity
)
from domain.repositories import AbstractUsersRepository
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.databases.mappers import AbstractUsersRepositoryMapper
from infrastructure.databases.postgres.models import (
    UserModel,
    RoleModel,
    SettingsModel
)
from infrastructure.databases.postgres.repositories import BaseRepository
from infrastructure.databases.shared import (
    IntegrityCodesEnum,
    RepositoryOperationsEnum
)


class UsersRepository(AbstractUsersRepository, BaseRepository):
    """
    Repository of the 'users' table, see :class:`AbstractUsersRepository`.
    """
    users_mapper: AbstractUsersRepositoryMapper
    logger: AbstractLogger

    def __init__(
        self,
        async_session: async_sessionmaker,
        users_mapper: AbstractUsersRepositoryMapper,
        logger: AbstractLogger
    ):
        super().__init__(async_session)

        self.users_mapper = users_mapper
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
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        sqlstate = getattr(e.orig, "sqlstate", None)
        details = self.parse_asyncpg_detail_to_dict(e)

        if sqlstate == IntegrityCodesEnum.FOREIGN_KEY_VIOLATION:
            if operation in [
                RepositoryOperationsEnum.CREATE,
                RepositoryOperationsEnum.UPDATE
            ]:
                role_id = details.get("role_id")

                raise NotFoundError("Role {role_id} not found", role_id=role_id) from e

        if sqlstate == IntegrityCodesEnum.UNIQUE_VIOLATION:
            if operation in [
                RepositoryOperationsEnum.CREATE,
                RepositoryOperationsEnum.UPDATE
            ]:
                user_login = details.get("login")

                raise ConflictError('User "{user_login}" already exists', user_login=user_login) from e

        self.logger.exception(f"Unhandled DB integrity error during {operation}:")
        raise UnexpectedError("Internal server error") from e

    async def get_page(
        self,
        entity: UsersGetPageEntity,
        session: Optional[AsyncSession] = None
    ) -> UsersPageEntity:
        """
        Gets one page of users.

        Parameters:
        - entity: :class:`UsersGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UsersPageEntity: :class:`UsersPageEntity` with the rows and the total count.
        """
        async with self._get_session(session) as session:
            stmt = select(
                UserModel
            ).options(
                joinedload(UserModel.role),
                joinedload(UserModel.settings)
            )

            if entity.search:
                search = entity.search.value

                stmt = stmt.filter(
                    UserModel.login.icontains(search, autoescape=True) |
                    UserModel.role.has(
                        RoleModel.name.icontains(search, autoescape=True)
                    )
                )

            if entity.sort_field:
                sort_col = getattr(UserModel, entity.sort_field)

                stmt = stmt.order_by(
                    sort_col.desc() if entity.sort_direction == "desc" else sort_col.asc()
                )

            stmt = stmt.order_by(
                UserModel.id.asc()
            )

            records, total, page, pages = await self.paginate(
                session=session,
                stmt=stmt,
                page=entity.page.value,
                limit=entity.limit.value
            )

            records = cast(List[UserModel], records)

            users = self.users_mapper.models_to_entities(
                models=records
            )

            return UsersPageEntity(
                users=users,
                total=total,
                page=page,
                pages=pages
            )

    async def get_one_by_id(
        self,
        user_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[UserEntity]:
        """
        Gets a user by the ID.

        Parameters:
        - user_id: ID of the user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                UserModel
            ).options(
                joinedload(UserModel.role),
                joinedload(UserModel.settings)
            ).filter(
                UserModel.id == user_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.users_mapper.model_to_entity(
                model=record
            )

    async def get_one_by_login(
        self,
        login: str,
        session: Optional[AsyncSession] = None
    ) -> Optional[UserEntity]:
        """
        Gets a user by the login.

        Parameters:
        - login: Login of the user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                UserModel
            ).options(
                joinedload(UserModel.role),
                joinedload(UserModel.settings)
            ).filter(
                UserModel.login == login
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.users_mapper.model_to_entity(
                model=record
            )

    async def create_one(
        self,
        entity: UserCreateEntity,
        session: Optional[AsyncSession] = None
    ) -> UserEntity:
        """
        Creates a user.

        Parameters:
        - entity: :class:`UserCreateEntity` with the values of the new user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was created.

        Raises:
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            user_record = self.users_mapper.create_entity_to_model(
                entity=entity
            )

            try:
                session.add(user_record)
                await session.flush()

                settings_record = SettingsModel(
                    user_id=user_record.id
                )

                session.add(settings_record)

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

            stmt = select(
                UserModel
            ).options(
                joinedload(UserModel.role),
                joinedload(UserModel.settings)
            ).filter(
                UserModel.id == user_record.id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            return self.users_mapper.model_to_entity(
                model=record
            )

    async def update_one(
        self,
        entity: UserUpdateEntity,
        session: Optional[AsyncSession] = None
    ) -> Optional[UserEntity]:
        """
        Changes a user.

        Parameters:
        - entity: :class:`UserUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` after the change, or None if it does not exist.

        Raises:
        - NotFoundError: If the role does not exist.
        - ConflictError: If the login is taken by another user.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                UserModel
            ).options(
                joinedload(UserModel.role),
                joinedload(UserModel.settings)
            ).filter(
                UserModel.id == entity.id
            )

            try:
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                record = self.users_mapper.update_entity_to_model(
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

            if entity.role_id is not None:
                await session.refresh(record, attribute_names=["role"])

            return self.users_mapper.model_to_entity(
                model=record
            )

    async def delete_one(
        self,
        user_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[UserEntity]:
        """
        Deletes a user.

        Parameters:
        - user_id: ID of the user.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - UserEntity: :class:`UserEntity` that was deleted, or None if it does not exist.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                UserModel
            ).options(
                joinedload(UserModel.role),
                joinedload(UserModel.settings)
            ).where(
                UserModel.id == user_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            entity = self.users_mapper.model_to_entity(
                model=record
            )

            stmt = delete(
                UserModel
            ).where(
                UserModel.id == user_id
            )

            await session.execute(stmt)

            if not session_provided:
                await session.commit()

            return entity

    async def delete_many(
        self,
        user_ids: Batch[int],
        session: Optional[AsyncSession] = None
    ) -> List[UserEntity]:
        """
        Deletes several users with one statement. IDs that do not exist are skipped.

        Parameters:
        - user_ids: IDs of the users.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`UserEntity` objects.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                UserModel
            ).options(
                joinedload(UserModel.role),
                joinedload(UserModel.settings)
            ).where(
                UserModel.id.in_(user_ids.value)
            )

            result = await session.execute(stmt)
            records = cast(List[UserModel], result.scalars().all())

            entities = self.users_mapper.models_to_entities(
                models=records
            )

            stmt = delete(
                UserModel
            ).where(
                UserModel.id.in_(user_ids.value)
            )

            await session.execute(stmt)

            if not session_provided:
                await session.commit()

            return entities