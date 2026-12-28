#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from sqlalchemy import Integer, String, Enum, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from domain.enums import PermissionEnum
from infrastructure.databases.postgres.models import BaseModel


class RoleModel(BaseModel):
    """
    Row of the 'users_roles' table.
    """
    __tablename__ = "users_roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    permissions: Mapped[List[PermissionEnum]] = mapped_column(ARRAY(Enum(PermissionEnum)), nullable=False, default=list)

    users = relationship(
        "UserModel",
        back_populates="role",
        lazy="raise"
    )