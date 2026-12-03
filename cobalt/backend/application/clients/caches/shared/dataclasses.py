#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from typing import Generic, Optional, TypeVar

from application.dtos.base import BaseDto

DtoType = TypeVar("DtoType", bound=BaseDto)


@dataclass(slots=True)
class CacheEntry(Generic[DtoType]):
    """
    Result of reading a cached item or page; pass it back to `set_item`/`set_page` to cache the loaded value.

    - key: Cache key, or None if the cache could not be read.
    - version_key: Version key of the resource.
    - version: Resource version at the moment of reading, or None if the cache could not be read (such an entry
      is never written).
    - value: Cached value, or None on a miss.
    """
    key: Optional[str]
    version_key: str
    version: Optional[str]
    value: Optional[DtoType]
