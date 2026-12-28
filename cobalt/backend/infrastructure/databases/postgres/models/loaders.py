#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from sqlalchemy import Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from infrastructure.databases.postgres.models import BaseModel


class LoaderModel(BaseModel):
    """
    Row of the 'games_loaders' table.
    """
    __tablename__ = "games_loaders"
    __table_args__ = (
        UniqueConstraint("game_id", "name", name="uq_game_id_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_id: Mapped[int] = mapped_column(Integer, ForeignKey("games.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(32), nullable=False)
    versions: Mapped[List[str]] = mapped_column(JSONB, nullable=False)

    game = relationship(
        "GameModel",
        back_populates="loaders",
        lazy="raise"
    )