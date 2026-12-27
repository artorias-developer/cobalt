#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass

from domain.enums import (
    SortDirectionEnum,
    AttributeSortFieldEnum
)
from domain.value_objects import (
    AttributeKey,
    PageNumber,
    PageLimit,
    Search
)


@dataclass(slots=True)
class AttributeEntity:
    """
    Attribute of a server.
    """
    id: int
    server_id: int
    key: AttributeKey
    value: str
    created_at: datetime
    updated_at: datetime

@dataclass(slots=True)
class AttributesPageEntity:
    """
    One page of attributes with the total count.
    """
    attributes: List[AttributeEntity]
    total: int
    page: int
    pages: int

@dataclass(slots=True)
class AttributesGetPageEntity:
    """
    Page, search and sorting of a page of attributes.
    """
    page: PageNumber = PageNumber(1)
    search: Optional[Search] = None
    sort_field: AttributeSortFieldEnum = AttributeSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: PageLimit = PageLimit(10)

@dataclass(slots=True)
class AttributeCreateEntity:
    """
    Values of a new attribute of a server.
    """
    key: AttributeKey
    value: str

@dataclass(slots=True)
class AttributeUpdateEntity:
    """
    Changed values of an attribute of a server. A value that is None does not change.
    """
    id: int
    key: Optional[AttributeKey] = None
    value: Optional[str] = None