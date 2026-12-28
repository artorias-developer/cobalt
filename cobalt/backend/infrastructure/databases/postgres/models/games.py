#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.databases.postgres.models import BaseModel


class GameModel(BaseModel):
    """
    Row of the 'games' table.
    """
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(32), nullable=False)

    servers = relationship(
        "ServerModel",
        back_populates="game",
        lazy="raise",
        cascade="all, delete-orphan"
    )

    loaders = relationship(
        "LoaderModel",
        back_populates="game",
        lazy="raise",
        cascade="all, delete-orphan"
    )