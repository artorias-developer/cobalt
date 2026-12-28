#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import NoReturn, Optional, List, cast

from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from domain.exceptions import (
    ConflictError,
    UnexpectedError
)
from domain.entities import (
    GameEntity,
    GamesPageEntity,
    GamesGetPageEntity,
    GameCreateEntity,
    GameUpdateEntity
)
from domain.repositories import AbstractGamesRepository
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.databases.mappers import AbstractGamesRepositoryMapper
from infrastructure.databases.postgres.models import (
    GameModel,
    LoaderModel
)
from infrastructure.databases.postgres.repositories import BaseRepository
from infrastructure.databases.shared import (
    IntegrityCodesEnum,
    RepositoryOperationsEnum
)


class GamesRepository(AbstractGamesRepository, BaseRepository):
    """
    Repository of the 'games' table, see :class:`AbstractGamesRepository`.
    """
    games_mapper: AbstractGamesRepositoryMapper
    logger: AbstractLogger

    def __init__(
        self,
        async_session: async_sessionmaker,
        games_mapper: AbstractGamesRepositoryMapper,
        logger: AbstractLogger
    ):
        super().__init__(async_session)

        self.games_mapper = games_mapper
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
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        sqlstate = getattr(e.orig, "sqlstate", None)
        details = self.parse_asyncpg_detail_to_dict(e)

        if sqlstate == IntegrityCodesEnum.UNIQUE_VIOLATION:
            if operation in [
                RepositoryOperationsEnum.CREATE,
                RepositoryOperationsEnum.UPDATE
            ]:
                game_name = details.get("name")

                raise ConflictError('Game "{name}" already exists', name=game_name) from e

        self.logger.exception(f"Unhandled DB integrity error during {operation}:")
        raise UnexpectedError("Internal server error") from e

    async def get_page(
        self,
        entity: GamesGetPageEntity,
        session: Optional[AsyncSession] = None
    ) -> GamesPageEntity:
        """
        Gets one page of games.

        Parameters:
        - entity: :class:`GamesGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GamesPageEntity: :class:`GamesPageEntity` with the rows and the total count.
        """
        async with self._get_session(session) as session:
            stmt = select(
                GameModel
            ).options(
                selectinload(GameModel.loaders)
            )

            if entity.search:
                search = entity.search.value

                stmt = stmt.filter(
                    GameModel.name.icontains(search, autoescape=True) |
                    GameModel.loaders.any(
                        LoaderModel.name.icontains(search, autoescape=True)
                    )
                )

            if entity.sort_field:
                sort_col = getattr(GameModel, entity.sort_field)

                stmt = stmt.order_by(
                    sort_col.desc() if entity.sort_direction == "desc" else sort_col.asc()
                )

            stmt = stmt.order_by(
                GameModel.id.asc()
            )

            records, total, page, pages = await self.paginate(
                session=session,
                stmt=stmt,
                page=entity.page.value,
                limit=entity.limit.value
            )

            records = cast(List[GameModel], records)

            games = self.games_mapper.models_to_entities(
                models=records
            )

            return GamesPageEntity(
                games=games,
                total=total,
                page=page,
                pages=pages
            )

    async def get_one_by_id(
        self,
        game_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[GameEntity]:
        """
        Gets a game by the ID.

        Parameters:
        - game_id: ID of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                GameModel
            ).options(
                selectinload(GameModel.loaders)
            ).filter(
                GameModel.id == game_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.games_mapper.model_to_entity(
                model=record
            )

    async def get_one_by_name(
        self,
        name: str,
        session: Optional[AsyncSession] = None
    ) -> Optional[GameEntity]:
        """
        Gets a game by the name.

        Parameters:
        - name: Name of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                GameModel
            ).options(
                selectinload(GameModel.loaders)
            ).filter(
                GameModel.name == name
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.games_mapper.model_to_entity(
                model=record
            )

    async def create_one(
        self,
        entity: GameCreateEntity,
        session: Optional[AsyncSession] = None
    ) -> GameEntity:
        """
        Adds a game.

        Parameters:
        - entity: :class:`GameCreateEntity` with the values of the new game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was created.

        Raises:
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            record = self.games_mapper.create_entity_to_model(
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

            stmt = select(
                GameModel
            ).options(
                selectinload(GameModel.loaders)
            ).filter(
                GameModel.id == record.id
            )

            result = await session.execute(stmt)

            return self.games_mapper.model_to_entity(
                model=result.scalars().first()
            )

    async def update_one(
        self,
        entity: GameUpdateEntity,
        session: Optional[AsyncSession] = None
    ) -> Optional[GameEntity]:
        """
        Changes a game.

        Parameters:
        - entity: :class:`GameUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If a game with this name exists.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                GameModel
            ).options(
                selectinload(GameModel.loaders)
            ).filter(
                GameModel.id == entity.id
            )

            try:
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                record = self.games_mapper.update_entity_to_model(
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

            return self.games_mapper.model_to_entity(
                model=record
            )

    async def delete_one(
        self,
        game_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[GameEntity]:
        """
        Deletes a game.

        Parameters:
        - game_id: ID of the game.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - GameEntity: :class:`GameEntity` that was deleted, or None if it does not exist.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                GameModel
            ).options(
                selectinload(GameModel.loaders)
            ).where(
                GameModel.id == game_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            entity = self.games_mapper.model_to_entity(
                model=record
            )

            stmt = delete(
                GameModel
            ).where(
                GameModel.id == game_id
            )

            await session.execute(stmt)

            if not session_provided:
                await session.commit()

            return entity