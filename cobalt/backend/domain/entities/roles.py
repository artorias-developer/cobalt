#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass

from domain.enums import (
    PermissionEnum,
    SortDirectionEnum,
    RoleSortFieldEnum
)
from domain.value_objects import (
    RoleName,
    PageNumber,
    PageLimit,
    Search
)


@dataclass(slots=True)
class RoleEntity:
    """
    Role.
    """
    id: int
    name: RoleName
    permissions: List[PermissionEnum]
    created_at: datetime
    updated_at: datetime

@dataclass(slots=True)
class RolesPageEntity:
    """
    One page of roles with the total count.
    """
    roles: List[RoleEntity]
    total: int
    page: int
    pages: int

@dataclass(slots=True)
class RolesGetPageEntity:
    """
    Page, search and sorting of a page of roles.
    """
    page: PageNumber = PageNumber(1)
    search: Optional[Search] = None
    sort_field: RoleSortFieldEnum = RoleSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: PageLimit = PageLimit(10)

@dataclass(slots=True)
class RoleCreateEntity:
    """
    Values of a new role.
    """
    name: RoleName
    permissions: List[PermissionEnum]

@dataclass(slots=True)
class RoleUpdateEntity:
    """
    Changed values of a role. A value that is None does not change.
    """
    id: int
    name: Optional[RoleName] = None
    permissions: Optional[List[PermissionEnum]] = None
