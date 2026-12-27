#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import Optional, List

from application.dtos.base import BaseDto
from domain.enums import SortDirectionEnum, AttributeSortFieldEnum


class AttributeDto(BaseDto):
    """
    Attribute of a server.
    """
    id: int
    server_id: int
    key: str
    value: str
    created_at: datetime
    updated_at: datetime

class AttributesPageDto(BaseDto):
    """
    One page of attributes with the total count.
    """
    attributes: List[AttributeDto]
    total: int
    page: int
    pages: int

class AttributesGetPageDto(BaseDto):
    """
    Page, search and sorting of a page of attributes.
    """
    page: int
    search: Optional[str] = None
    sort_field: AttributeSortFieldEnum = AttributeSortFieldEnum.ID
    sort_direction: SortDirectionEnum = SortDirectionEnum.DESC
    limit: int = 10

class AttributeCreateDto(BaseDto):
    """
    Values of a new attribute of a server.
    """
    key: str
    value: str

class AttributeUpdateDto(BaseDto):
    """
    Changed values of an attribute of a server. A value that is None does not change.
    """
    id: int
    key: Optional[str] = None
    value: Optional[str] = None
