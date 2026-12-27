#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import Optional, List
from dataclasses import dataclass

from domain.enums import (
    SortDirectionEnum,
    UserSortFieldEnum
)
from domain.value_objects import (
    Login,
    HashedPassword,
    Salt,
    PageNumber,
    PageLimit,
    Search
)
from domain.entities.roles import RoleEntity
from domain.entities.settings import SettingsEntity


@dataclass(slots=True)
class UserEntity:
    """
    User with the role, the settings and the password hash.
    """
    id: int
    login: Login
    hashed_password: HashedPassword
    salt: Salt
    sessions_version: str
    role: RoleEntity
    settings: SettingsEntity
    created_at: datetime
    updated_at: datetime

@dataclass(slots=True)
class UsersPageEntity:
    """
    One page of users with the total count.
    """
    users: List[UserEntity]
    total: int
    page: int
    pages: int

@dataclass(slots=True)
class UsersGetPageEntity:
    """
    Page, search and sorting of a page of users.
    """
    page: PageNumber = PageNumber(1)
    search: Optional[Search] = None
    sort_field: UserSortFieldEnum = UserSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: PageLimit = PageLimit(10)

@dataclass(slots=True)
class UserCreateEntity:
    """
    Values of a new user.
    """
    login: Login
    hashed_password: HashedPassword
    salt: Salt
    sessions_version: str
    role_id: int

@dataclass(slots=True)
class UserUpdateEntity:
    """
    Changed values of a user. A value that is None does not change.
    """
    id: int
    login: Optional[Login] = None
    hashed_password: Optional[HashedPassword] = None
    salt: Optional[Salt] = None
    sessions_version: Optional[str] = None
    role_id: Optional[int] = None
