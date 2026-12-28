#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.databases.postgres.models import BaseModel


class UserModel(BaseModel):
    """
    Row of the 'users' table.
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    login: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(128), nullable=False)
    salt: Mapped[str] = mapped_column(String(128), nullable=False)
    role_id: Mapped[int] = mapped_column(Integer, ForeignKey("users_roles.id"), nullable=False)
    sessions_version: Mapped[str] = mapped_column(String(32), nullable=False)

    role = relationship(
        "RoleModel",
        back_populates="users",
        lazy="raise"
    )

    settings = relationship(
        "SettingsModel",
        back_populates="user",
        lazy="raise",
        uselist=False
    )