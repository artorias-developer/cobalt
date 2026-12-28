#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime, timezone
from typing import Dict, List, NoReturn, Optional, cast

from sqlalchemy import select, delete, update
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from domain.enums import ServerStateEnum
from domain.value_objects import Batch
from domain.entities import (
    ServerEntity,
    ServersPageEntity,
    ServersGetPageEntity,
    ServerCreateEntity,
    ServerUpdateEntity
)
from domain.exceptions import (
    ConflictError,
    UnexpectedError,
    NotFoundError
)
from domain.repositories import AbstractServersRepository
from application.contracts.loggers import AbstractLogger
from infrastructure.contracts.databases.mappers import AbstractServersRepositoryMapper
from infrastructure.databases.postgres.models import (
    ServerModel,
    GameModel,
    LoaderModel
)
from infrastructure.databases.postgres.repositories import BaseRepository
from infrastructure.databases.shared import (
    IntegrityCodesEnum,
    RepositoryOperationsEnum
)


class ServersRepository(AbstractServersRepository, BaseRepository):
    """
    Repository of the 'servers' table, see :class:`AbstractServersRepository`.
    """
    servers_mapper: AbstractServersRepositoryMapper
    logger: AbstractLogger

    def __init__(
        self,
        async_session: async_sessionmaker,
        servers_mapper: AbstractServersRepositoryMapper,
        logger: AbstractLogger
    ):
        super().__init__(async_session)

        self.servers_mapper = servers_mapper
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
        - ConflictError: If the name is taken by another server.
        - NotFoundError: If the game or the loader does not exist.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        sqlstate = getattr(e.orig, "sqlstate", None)
        details = self.parse_asyncpg_detail_to_dict(e)

        if sqlstate == IntegrityCodesEnum.UNIQUE_VIOLATION:
            if operation in [
                RepositoryOperationsEnum.CREATE,
                RepositoryOperationsEnum.UPDATE
            ]:
                server_name = details.get("name")

                raise ConflictError('Server "{name}" already exists', name=server_name) from e

        if sqlstate == IntegrityCodesEnum.FOREIGN_KEY_VIOLATION:
            if operation == RepositoryOperationsEnum.CREATE:
                game_id = details.get("game_id")
                loader_id = details.get("loader_id")

                raise NotFoundError(
                    "Game {game_id} or loader {loader_id} not found",
                    game_id=game_id,
                    loader_id=loader_id
                ) from e

        self.logger.exception(f"Unhandled DB integrity error during {operation}:")
        raise UnexpectedError("Internal server error") from e

    async def get_page(
        self,
        entity: ServersGetPageEntity,
        session: Optional[AsyncSession] = None
    ) -> ServersPageEntity:
        """
        Gets one page of servers.

        Parameters:
        - entity: :class:`ServersGetPageEntity` with the page, search and sorting.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServersPageEntity: :class:`ServersPageEntity` with the rows and the total count.
        """
        async with self._get_session(session) as session:
            stmt = select(
                ServerModel
            ).options(
                joinedload(ServerModel.game),
                joinedload(ServerModel.loader),
                selectinload(ServerModel.attributes)
            )

            if entity.search:
                search = entity.search.value

                stmt = stmt.filter(
                    ServerModel.name.icontains(search, autoescape=True) |
                    ServerModel.version.icontains(search, autoescape=True) |
                    ServerModel.game.has(
                        GameModel.name.icontains(search, autoescape=True)
                    ) |
                    ServerModel.loader.has(
                        LoaderModel.name.icontains(search, autoescape=True)
                    )
                )

            if entity.sort_field:
                sort_col = getattr(ServerModel, entity.sort_field)

                stmt = stmt.order_by(
                    sort_col.desc() if entity.sort_direction == "desc" else sort_col.asc()
                )

            stmt = stmt.order_by(
                ServerModel.id.asc()
            )

            records, total, page, pages = await self.paginate(
                session=session,
                stmt=stmt,
                page=entity.page.value,
                limit=entity.limit.value
            )

            records = cast(List[ServerModel], records)

            servers = self.servers_mapper.models_to_entities(
                models=records
            )

            return ServersPageEntity(
                servers=servers,
                total=total,
                page=page,
                pages=pages
            )

    async def get_one_by_id(
        self,
        server_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[ServerEntity]:
        """
        Gets a server by the ID.

        Parameters:
        - server_id: ID of the server.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` that was found, or None if it does not exist.
        """
        async with self._get_session(session) as session:
            stmt = select(
                ServerModel
            ).options(
                joinedload(ServerModel.game),
                joinedload(ServerModel.loader),
                selectinload(ServerModel.attributes)
            ).filter(
                ServerModel.id == server_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            return self.servers_mapper.model_to_entity(
                model=record
            )

    async def get_many_by_ids(
        self,
        server_ids: Batch[int],
        session: Optional[AsyncSession] = None
    ) -> List[ServerEntity]:
        """
        Gets multiple existing servers by IDs.

        Parameters:
        - server_ids: IDs of the servers.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`ServerEntity` objects.
        """
        async with self._get_session(session) as session:
            stmt = select(
                ServerModel
            ).options(
                joinedload(ServerModel.game),
                joinedload(ServerModel.loader),
                selectinload(ServerModel.attributes)
            ).where(
                ServerModel.id.in_(server_ids.value)
            )

            result = await session.execute(stmt)
            records = cast(List[ServerModel], result.scalars().all())

            return self.servers_mapper.models_to_entities(
                models=records
            )

    async def create_one(
        self,
        entity: ServerCreateEntity,
        session: Optional[AsyncSession] = None
    ) -> ServerEntity:
        """
        Creates a server.

        Parameters:
        - entity: :class:`ServerCreateEntity` with the values of the new server.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` that was created.

        Raises:
        - ConflictError: If the name is taken by another server.
        - NotFoundError: If the game or the loader does not exist.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            record = self.servers_mapper.create_entity_to_model(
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
                ServerModel
            ).options(
                joinedload(ServerModel.game),
                joinedload(ServerModel.loader),
                selectinload(ServerModel.attributes)
            ).filter(
                ServerModel.id == record.id
            )

            result = await session.execute(stmt)

            return self.servers_mapper.model_to_entity(
                model=result.scalars().first()
            )

    async def update_one(
        self,
        entity: ServerUpdateEntity,
        session: Optional[AsyncSession] = None
    ) -> Optional[ServerEntity]:
        """
        Changes a server.

        Parameters:
        - entity: :class:`ServerUpdateEntity` with the changed values.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` after the change, or None if it does not exist.

        Raises:
        - ConflictError: If the name is taken by another server.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                ServerModel
            ).options(
                joinedload(ServerModel.game),
                joinedload(ServerModel.loader),
                selectinload(ServerModel.attributes)
            ).filter(
                ServerModel.id == entity.id
            )

            try:
                result = await session.execute(stmt)
                record = result.scalars().first()

                if not record:
                    return None

                record = self.servers_mapper.update_entity_to_model(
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

            return self.servers_mapper.model_to_entity(
                model=record
            )

    async def get_many_by_state(
        self,
        state: ServerStateEnum,
        session: Optional[AsyncSession] = None
    ) -> List[ServerEntity]:
        """
        Gets every existing server in the state.

        Parameters:
        - state: Server state.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: :class:`ServerEntity` objects.
        """
        async with self._get_session(session) as session:
            stmt = select(
                ServerModel
            ).options(
                joinedload(ServerModel.game),
                joinedload(ServerModel.loader),
                selectinload(ServerModel.attributes)
            ).where(
                ServerModel.state == state
            )

            result = await session.execute(stmt)
            records = cast(List[ServerModel], result.scalars().all())

            return self.servers_mapper.models_to_entities(
                models=records
            )

    async def get_states(
        self,
        session: Optional[AsyncSession] = None
    ) -> Dict[int, ServerStateEnum]:
        """
        Gets the states of all servers without the rest of their data.

        Parameters:
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - Dict: State by the ID of the server.
        """
        async with self._get_session(session) as session:
            stmt = select(
                ServerModel.id,
                ServerModel.state
            )

            result = await session.execute(stmt)

            return {
                server_id: state
                for server_id, state in result.all()
            }

    async def update_many_states(
        self,
        from_states: List[ServerStateEnum],
        to_state: ServerStateEnum,
        updated_before: Optional[datetime] = None,
        server_ids: Optional[Batch[int]] = None,
        session: Optional[AsyncSession] = None
    ) -> List[int]:
        """
        Moves every server in one of the states to another state with one statement.

        The statement bypasses the ORM, so `updated_at` is set here explicitly.

        Parameters:
        - from_states: States of the servers to update.
        - to_state: New state.
        - updated_before: Only servers last updated before this moment (all when None).
        - server_ids: Only these servers (all when None).
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - List: IDs of the updated servers.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = update(
                ServerModel
            ).where(
                ServerModel.state.in_(from_states)
            ).values(
                state=to_state,
                updated_at=datetime.now(timezone.utc)
            ).returning(
                ServerModel.id
            )

            if updated_before is not None:
                stmt = stmt.where(
                    ServerModel.updated_at < updated_before
                )

            if server_ids is not None:
                stmt = stmt.where(
                    ServerModel.id.in_(server_ids.value)
                )

            result = await session.execute(stmt)
            updated_ids = list(result.scalars().all())

            if not session_provided:
                await session.commit()

            return updated_ids

    async def delete_one(
        self,
        server_id: int,
        session: Optional[AsyncSession] = None
    ) -> Optional[ServerEntity]:
        """
        Deletes a server.

        Parameters:
        - server_id: ID of the server.
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Returns:
        - ServerEntity: :class:`ServerEntity` that was deleted, or None if it does not exist.
        """
        session_provided = session is not None

        async with self._get_session(session) as session:
            stmt = select(
                ServerModel
            ).options(
                joinedload(ServerModel.game),
                joinedload(ServerModel.loader),
                selectinload(ServerModel.attributes)
            ).where(
                ServerModel.id == server_id
            )

            result = await session.execute(stmt)
            record = result.scalars().first()

            if not record:
                return None

            entity = self.servers_mapper.model_to_entity(
                model=record
            )

            stmt = delete(
                ServerModel
            ).where(
                ServerModel.id == server_id
            )

            await session.execute(stmt)

            if not session_provided:
                await session.commit()

            return entity
