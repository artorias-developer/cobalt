#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpServersRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the servers. Implemented by :class:`HttpServersRouter`.
    """

    @abstractmethod
    async def get_page(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets one page of servers.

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
        Gets a server by the ID.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist.
        """
        ...

    @abstractmethod
    async def create_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Creates a server and puts its installation into the queue.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the game does not have this loader, if the loader does not have this version, or if the game
          or the loader does not exist or is not enabled.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
        """
        ...

    @abstractmethod
    async def update_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Changes a server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If a value is not valid.
        - ConflictError: If the name is taken by another server.
        - UnexpectedError: If the database rejects the data for an unknown reason.
        - NotFoundError: If the server does not exist.
        """
        ...

    @abstractmethod
    async def upgrade_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Starts the upgrade of a server to a newer version. It goes on in the queue.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, if the game or the loader does not exist or is not enabled, or if
          the loader does not have this version.
        - ConflictError: If the server is still being installed, if the server is already being upgraded, if the server
          is being deleted, if the game does not support upgrades, if the server already has this version, or if the
          version is not newer than the installed one.
        - UnexpectedError: If the source of the game files cannot be reached, or if the database rejects the data for an
          unknown reason.
        - ValidationError: If a value is not valid.
        """
        ...

    @abstractmethod
    async def delete_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Puts the deletion of a server with the containers and files into the queue.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the state of a server has changed
          in the meantime.
        """
        ...

    @abstractmethod
    async def delete_many(self, *args: Any, **kwargs: Any) -> Any:
        """
        Puts the deletion of several servers with the containers and files into the queue.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If the list is empty or too long.
        - NotFoundError: If a server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If a server is being installed, upgraded or deleted, or if the state of a server has changed in
          the meantime.
        """
        ...

    @abstractmethod
    async def cancel_one(self, *args: Any, **kwargs: Any) -> Any:
        """
        Cancels the installation or the upgrade that is running for a server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, or if the game or the loader does not exist or is not enabled.
        - ConflictError: If no installation or upgrade is running.
        """
        ...

    @abstractmethod
    async def start(self, *args: Any, **kwargs: Any) -> Any:
        """
        Starts the container of a server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        ...

    @abstractmethod
    async def stop(self, *args: Any, **kwargs: Any) -> Any:
        """
        Stops the container of a server and waits until the game has saved the world.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        ...

    @abstractmethod
    async def restart(self, *args: Any, **kwargs: Any) -> Any:
        """
        Stops the container of a server and starts it again.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, or if the server is not installed.
        """
        ...

    @abstractmethod
    async def execute(self, *args: Any, **kwargs: Any) -> Any:
        """
        Sends a command to the console of the game. Its answer comes with the logs.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - ValidationError: If the command has control characters such as a line break, or if a value is not valid.
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        - ConflictError: If the server is being installed, upgraded or deleted, if the server is not installed, or if
          the server is not running.
        """
        ...

    @abstractmethod
    async def status(self, *args: Any, **kwargs: Any) -> Any:
        """
        Gets whether the container of a server runs and the port of the server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - NotFoundError: If the server does not exist, or if the game does not exist or its module is not enabled.
        """
        ...