#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from contextlib import asynccontextmanager
from math import ceil
from re import compile
from typing import Tuple, Sequence, Dict, Optional, AsyncGenerator

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.exc import IntegrityError


class BaseRepository:
    """
    Common parts of the Postgres repositories: sessions, pagination and the details of integrity errors.
    """
    REGEX_DETAIL_KEY = compile(r"Key \((.*?)\)=\((.*?)\)")

    session_factory: async_sessionmaker[AsyncSession]

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession]
    ):
        self.session_factory = session_factory

    @asynccontextmanager
    async def _get_session(
        self,
        session: Optional[AsyncSession] = None
    ) -> AsyncGenerator[AsyncSession, None]:
        """
        Yields the given session, so the call becomes a part of its transaction, or opens a new one for this call.

        Parameters:
        - session: Session of an open transaction. Without it the call uses a session of its own.

        Yields:
        - AsyncSession: Given session or a new one, which is closed after the call.
        """
        if session is not None:
            yield session
        else:
            async with self.session_factory() as new_session:
                yield new_session

    @staticmethod
    async def paginate(
        session: AsyncSession,
        stmt,
        page: int,
        limit: int = 10
    ) -> Tuple[Sequence, int, int, int]:
        """
        Loads one page of a statement together with the total count. The count ignores the sorting, it would only cost
        time.

        Parameters:
        - session: Database session.
        - stmt: Statement to load.
        - page: Page number, starts at 1.
        - limit: Number of rows on a page.

        Returns:
        - Tuple: List of records, total count, current page, total pages.
        """
        count_stmt = select(
            func.count()
        ).select_from(
            stmt.order_by(None).subquery()
        )

        count_result = await session.execute(count_stmt)

        total = count_result.scalar() or 0
        offset = (page - 1) * limit

        stmt = stmt.limit(
            limit
        ).offset(
            offset
        )

        result = await session.execute(stmt)

        items = result.scalars().all()
        pages = ceil(total / limit) if total else 0

        return items, total, page, pages

    def parse_asyncpg_detail_to_dict(
        self,
        e: IntegrityError
    ) -> Dict[str, str]:
        """
        Extracts key=value pairs from the asyncpg error DETAIL.

        Parameters:
        - e: Error of the database.

        Returns:
        - Dict: Dictionary of key value pairs.
        """
        orig = getattr(e, "orig", None)
        # SQLAlchemy wraps the error of asyncpg, only the original one has the detail.
        pg_exc = getattr(orig, "__cause__", None) or orig
        detail = getattr(pg_exc, "detail", None)

        if not detail:
            detail = orig.args[0] if orig is not None and orig.args else str(e)

        match = self.REGEX_DETAIL_KEY.search(detail)

        if not match:
            return {}

        keys = match.group(1).split(", ")
        values = match.group(2).split(", ")

        return dict(zip(keys, values))
