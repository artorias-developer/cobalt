#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy import Integer, String, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.databases.postgres.models import BaseModel


class AttributeModel(BaseModel):
    """
    Row of the 'servers_attributes' table.
    """
    __tablename__ = "servers_attributes"
    __table_args__ = (
        UniqueConstraint("server_id", "key", name="uq_server_id_key"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    server_id: Mapped[int] = mapped_column(Integer, ForeignKey("servers.id", ondelete="CASCADE"), nullable=False)
    key: Mapped[str] = mapped_column(String(64), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)

    server = relationship(
        "ServerModel",
        back_populates="attributes",
        lazy="raise"
    )