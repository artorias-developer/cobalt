#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import Optional, List

from domain.enums import (
    PermissionEnum,
    SortDirectionEnum,
    RoleSortFieldEnum
)
from application.dtos.base import BaseDto


class RoleDto(BaseDto):
    """
    Role.
    """
    id: int
    name: str
    permissions: List[PermissionEnum]
    created_at: datetime
    updated_at: datetime

class RolesPageDto(BaseDto):
    """
    One page of roles with the total count.
    """
    roles: List[RoleDto]
    total: int
    page: int
    pages: int

class RolesGetPageDto(BaseDto):
    """
    Page, search and sorting of a page of roles.
    """
    page: int
    search: Optional[str] = None
    sort_field: RoleSortFieldEnum = RoleSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: int = 10

class RoleCreateDto(BaseDto):
    """
    Values of a new role.
    """
    name: str
    permissions: List[PermissionEnum]

class RoleUpdateDto(BaseDto):
    """
    Changed values of a role. A value that is None does not change.
    """
    name: Optional[str] = None
    permissions: Optional[List[PermissionEnum]] = None
