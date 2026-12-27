#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional

from domain.enums import (
    SortDirectionEnum,
    UserSortFieldEnum
)
from application.dtos.base import BaseDto
from application.dtos.roles import RoleDto
from application.dtos.settings import SettingsDto


class UserDto(BaseDto):
    """
    User without the password hash, see :class:`UserCredentialsDto`. `sessions_version` changes with the password and
    ends the old sessions.
    """
    id: int
    login: str
    sessions_version: str
    role: RoleDto
    settings: SettingsDto
    created_at: datetime
    updated_at: datetime

class UserCredentialsDto(BaseDto):
    """
    Password hash of a user for the authentication. It is kept apart from :class:`UserDto`, so the hash never gets into
    the cache or a response.
    """
    id: int
    hashed_password: str
    salt: str
    sessions_version: str

class UsersPageDto(BaseDto):
    """
    One page of users with the total count.
    """
    users: List[UserDto]
    total: int
    page: int
    pages: int

class UsersGetPageDto(BaseDto):
    """
    Page, search and sorting of a page of users.
    """
    page: int
    search: Optional[str] = None
    sort_field: UserSortFieldEnum = UserSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: int = 10

class UserCreateDto(BaseDto):
    """
    Values of a new user.
    """
    login: str
    password: str
    role_id: int

class UserUpdateDto(BaseDto):
    """
    Changed values of a user. A value that is None does not change.
    """
    login: Optional[str] = None
    password: Optional[str] = None
    role_id: Optional[int] = None
