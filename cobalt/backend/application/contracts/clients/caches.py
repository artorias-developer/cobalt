#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, Optional, Union, Iterable, Type, Dict

from application.clients.caches.shared import CacheEntry, DtoType


class AbstractCacheClient(ABC):
    """
    Abstract cache client.

    Cached DTOs are read with :meth:`get_item`/:meth:`get_page`, loaded by the caller on a miss, cached with
    :meth:`set_item`/:meth:`set_page` and invalidated with :meth:`invalidate`; the key layout (items, pages, versions,
    tags) is described in `CacheConstants`. Plain `get`/`set`/:meth:`delete` are for values that are not DTOs of a
    resource (sessions, metrics).
    """

    @abstractmethod
    async def initialize(self) -> None:
        """
        Open the connection to the cache server and prepare the client for use. Should be called on application startup
        if the client isn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def close(self) -> None:
        """
        Close the connection to the cache server and free all underlying resources. Should be called on application
        shutdown if the client wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    def format_key(
        self,
        template: str,
        **values: Any
    ) -> str:
        """
        Builds a cache key from a template of `CacheConstants`.

        Parameters:
        - template: Key template.
        - **values: Values of every placeholder of the template.

        Returns:
        - str: Cache key.

        Raises:
        - KeyError: If a placeholder has no value.
        """
        ...

    @abstractmethod
    async def get_item(
        self,
        key: str,
        version_key: str,
        dto_type: Type[DtoType]
    ) -> CacheEntry[DtoType]:
        """
        Reads a cached item together with the current resource version. Cache errors are logged and returned as an entry
        without a version.

        Parameters:
        - key: Item key.
        - version_key: Version key of the resource the item belongs to.
        - dto_type: DTO class of the item.

        Returns:
        - CacheEntry[DtoType]: Entry with the cached item in `value`, or None on a miss.
        """
        ...

    @abstractmethod
    async def set_item(
        self,
        entry: CacheEntry[DtoType],
        value: DtoType,
        expire: int,
        tags: Optional[Iterable[str]] = None
    ) -> None:
        """
        Caches an item loaded after :meth:`get_item` returned `entry`, if the resource version did not change since then
        (so data read before a concurrent write never gets into the cache), and registers it in the tags. Cache errors
        are logged.

        Parameters:
        - entry: Entry returned by :meth:`get_item`.
        - value: Loaded item.
        - expire: Expiration time in seconds.
        - tags: Tag keys the item is registered in.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def get_page(
        self,
        key_template: str,
        key_values: Dict[str, Any],
        version_key: str,
        dto_type: Type[DtoType]
    ) -> CacheEntry[DtoType]:
        """
        Reads a cached page. The page key is `key_template` filled with `key_values` and the current resource version.
        Cache errors are logged and returned as an entry without a key and version.

        Parameters:
        - key_template: Page key template with a `{version}` placeholder.
        - key_values: Values of the other placeholders.
        - version_key: Version key of the resource.
        - dto_type: DTO class of the page.

        Returns:
        - CacheEntry[DtoType]: Entry with the cached page in `value`, or None on a miss.
        """
        ...

    @abstractmethod
    async def set_page(
        self,
        entry: CacheEntry[DtoType],
        value: DtoType,
        expire: int
    ) -> None:
        """
        Caches a page loaded after :meth:`get_page` returned `entry`, if the resource version did not change since then.
        Cache errors are logged.

        Parameters:
        - entry: Entry returned by :meth:`get_page`.
        - value: Loaded page.
        - expire: Expiration time in seconds.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    async def invalidate(
        self,
        keys: Optional[Iterable[str]] = None,
        tags: Optional[Iterable[str]] = None,
        version_keys: Optional[Iterable[str]] = None,
        raise_on_error: bool = False
    ) -> None:
        """
        Atomically deletes items, deletes every item registered in the tags and replaces resource versions (which drops
        all their pages). Call it after the change is committed.

        Parameters:
        - keys: Item keys to delete.
        - tags: Tag keys whose items are deleted.
        - version_keys: Version keys to replace.
        - raise_on_error: If True, raises error instead of logging it.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        ...

    @abstractmethod
    async def get(
        self,
        key: str,
        raise_on_error: bool = False
    ) -> Optional[Any]:
        """
        Gets a plain cached value by its exact key.

        Parameters:
        - key: The cache key to get.
        - raise_on_error: If True, raises error instead of returning None on client errors.

        Returns:
        - Any: The cached value, or None if not found.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        ...

    @abstractmethod
    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
        raise_on_error: bool = False
    ) -> bool:
        """
        Sets a plain value in the cache.

        Parameters:
        - key: The key of the value.
        - value: The value to store.
        - expire: Optional expiration time in seconds.
        - raise_on_error: If True, raises error instead of returning False on client errors.

        Returns:
        - bool: True if the value was successfully set, False on error (when raise_on_error=False).

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        ...

    @abstractmethod
    async def expire(
        self,
        key: str,
        seconds: int,
        raise_on_error: bool = False
    ) -> None:
        """
        Sets a new expiration time for a key.

        Parameters:
        - key: The cache key.
        - seconds: Expiration time in seconds.
        - raise_on_error: If True, raises error instead of returning None on client errors.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        ...

    @abstractmethod
    async def delete(
        self,
        keys: Union[str, Iterable[str]],
        raise_on_error: bool = False
    ) -> None:
        """
        Deletes plain cached values by their exact keys.

        Parameters:
        - keys: A single key or an iterable of keys.
        - raise_on_error: If True, raises error instead of returning None on client errors.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        ...

    @abstractmethod
    async def clear(
        self,
        kept_prefixes: Iterable[str] = (),
        raise_on_error: bool = False
    ) -> None:
        """
        Clears all values except the ones to keep.

        Parameters:
        - kept_prefixes: Prefixes of the keys that are not deleted.
        - raise_on_error: If True, raises error instead of returning None on client errors.

        Returns:
        - None.

        Raises:
        - UnexpectedError: If the cache cannot be reached and `raise_on_error` is set.
        """
        ...
