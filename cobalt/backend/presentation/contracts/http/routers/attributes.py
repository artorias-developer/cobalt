#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpAttributesRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the attributes. Implemented by :class:`HttpAttributesRouter`.
    """

    @abstractmethod
    async def get_page(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets one page of attributes.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the page is empty.
        """
        ...

    @abstractmethod
    async def get_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets an attribute by the ID.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server or the attribute does not exist.
        """
        ...

    @abstractmethod
    async def create_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Creates an attribute.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def create_many(self, *args: Any, **kwargs: Any) -> Any:
        """
        Creates several attributes at once: all of them, or none.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        - NotFoundError: If the server does not exist.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        """
        ...

    @abstractmethod
    async def update_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Changes an attribute.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If neither a key nor a value is given, or if a value is not valid.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server or the attribute does not exist.
        """
        ...

    @abstractmethod
    async def update_many(self, *args: Any, **kwargs: Any) -> Any:
        """
        Changes several attributes in one transaction.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If the list is empty or too long, or if a value is not valid.
        - ConflictError: If the server already has an attribute with this key.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server or an attribute does not exist.
        """
        ...

    @abstractmethod
    async def delete_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Deletes an attribute.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server or the attribute does not exist.
        """
        ...

    @abstractmethod
    async def delete_many(self, *args: Any, **kwargs: Any) -> Any:
        """
        Deletes several attributes in one transaction.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If the server or an attribute does not exist.
        """
        ...
