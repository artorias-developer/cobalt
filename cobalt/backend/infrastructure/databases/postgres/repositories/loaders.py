#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import NoReturn, Optional

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from domain.exceptions import (
    ConflictError,
    UnexpectedError
)
from domain.entities import (
    LoaderEntity,
    LoaderCreateEntity,
    LoaderUpdateEntity
)
from domain.repositories import AbstractLoadersRepository
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.databases.mappers import AbstractLoadersRepositoryMapper
from infrastructure.databases.postgres.models import LoaderModel
from infrastructure.databases.postgres.repositories import BaseRepository
from infrastructure.databases.shared import (
    IntegrityCodesEnum,
    RepositoryOperationsEnum
)


class LoadersRepository(AbstractLoadersRepository, BaseRepository):
    """
    Repository of the 'games_loaders' table, see :class:`AbstractLoadersRepository`.
    """
    loaders_mapper: AbstractLoadersRepositoryMapper
    logger: AbstractLogger

    def __init__(
        self,
        async_session: async_sessionmaker,
        loaders_mapper: AbstractLoadersRepositoryMapper,
        logger: AbstractLogger
    ):
        super().__init__(async_session)

        self.loaders_mapper = loaders_mapper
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
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        sqlstate = getattr(e.orig, "sqlstate", None)
        details = self.parse_asyncpg_detail_to_dict(e)

        if sqlstate == IntegrityCodesEnum.UNIQUE_VIOLATION:
            if operation in [
                RepositoryOperationsEnum.CREATE,
                RepositoryOperationsEnum.UPDATE
            ]:
                loader_name = details.get("name")

                raise ConflictError('Loader "{name}" already exists', name=loader_name) from e

        self.logger.exception(f"Unhandled DB integrity error during {operation}:")
        raise UnexpectedError("Internal server error") from e

    async def get_one_by_id(
        self,
        loader_id: int,
        game_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[LoaderEntity]:
        """
        Gets a loader by the ID.

        Parameters:
        - loader_id: ID of the loader.
        - game_id: ID of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                LoaderModel
            ).filter(
                LoaderModel.id == loader_id,
                LoaderModel.game_id == game_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.loaders_mapper.model_to_entity(
                model=record
            )

    async def get_one_by_name(
        self,
        name: str,
        game_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[LoaderEntity]:
        """
        Gets a loader by the name.

        Parameters:
        - name: Name of the loader.
        - game_id: Game Loader ID.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                LoaderModel
            ).filter(
                LoaderModel.name == name,
                LoaderModel.game_id == game_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.loaders_mapper.model_to_entity(
                model=record
            )

    async def create_one(
        self,
        game_id: int,
        entity: LoaderCreateEntity,
        session: Optional[AsyncSession] = None
    ) -> LoaderEntity:
        """
        Creates a loader.

        Parameters:
        - game_id: ID of the game.
        - entity: :class:`LoaderCreateEntity` with the values of the new loader.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was created.

        Raises:
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            record = self.loaders_mapper.create_entity_to_model(
                game_id=game_id,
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

            return self.loaders_mapper.model_to_entity(
                model=record
            )

    async def update_one(
        self,
        game_id: int,
        entity: LoaderUpdateEntity,
        session: Optional[AsyncSession] = None
    ) -> Optional[LoaderEntity]:
        """
        Changes a loader.

        Parameters:
        - game_id: ID of the game.
        - entity: :class:`LoaderUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If the game already has a loader with this name.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                LoaderModel
            ).filter(
                LoaderModel.id == entity.id,
                LoaderModel.game_id == game_id
            )

            try:
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                record = self.loaders_mapper.update_entity_to_model(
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

            return self.loaders_mapper.model_to_entity(
                model=record
            )

    async def delete_one(
        self,
        game_id: int,
        loader_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[LoaderEntity]:
        """
        Deletes a loader.

        Parameters:
        - game_id: ID of the game.
        - loader_id: ID of the loader.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - LoaderEntity: :class:`LoaderEntity` that was deleted, or None if it does not exist.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = delete(
                LoaderModel
            ).where(
                LoaderModel.id == loader_id,
                LoaderModel.game_id == game_id
            ).returning(
                LoaderModel
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            if not session_provided:
                await session.commit()

            return self.loaders_mapper.model_to_entity(
                model=record
            )