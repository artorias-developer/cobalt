#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import Any

from presentation.contracts.http.routers import AbstractHttpRouter


class AbstractHttpFilesRouter(AbstractHttpRouter, ABC):
    """
    HTTP endpoints of the files. Implemented by :class:`HttpFilesRouter`.
    """

    @abstractmethod
    async def get_list(self, *args: Any, **kwargs: Any) -> Any:
        """
        Lists a directory, directories first.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the path does not exist, or if the path is not a directory.
        """
        ...

    @abstractmethod
    async def get_content(self, *args: Any, **kwargs: Any) -> Any:
        """
        Reads a text file for the editor.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the file does not exist, or if the path is not a file.
        - ConflictError: If the file is too large for the editor.
        """
        ...

    @abstractmethod
    async def save_content(self, *args: Any, **kwargs: Any) -> Any:
        """
        Replaces the text of an existing file.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the file does not exist, or if the path is not a file.
        - ConflictError: If the file is not UTF-8 text, or if the file is too large for the editor.
        """
        ...

    @abstractmethod
    async def create(self, *args: Any, **kwargs: Any) -> Any:
        """
        Creates a file or a directory.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - ConflictError: If the path already exists.
        """
        ...

    @abstractmethod
    async def upload(self, *args: Any, **kwargs: Any) -> Any:
        """
        Uploads files to a directory. They are read in chunks and never held in memory as a whole.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path is not a directory, or if the path does not exist.
        - ConflictError: If a directory has the name of an uploaded file.
        """
        ...

    @abstractmethod
    async def download(self, *args: Any, **kwargs: Any) -> Any:
        """
        Downloads files and directories as one ZIP archive.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        ...

    @abstractmethod
    async def move(self, *args: Any, **kwargs: Any) -> Any:
        """
        Moves files and directories to another directory. It stops at the first name that is taken there, what was moved
        before stays moved.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the destination does not exist, if the destination is not a directory, or if the path does
          not exist.
        - ConflictError: If a directory would be moved into itself, or if the name is taken.
        """
        ...

    @abstractmethod
    async def rename(self, *args: Any, **kwargs: Any) -> Any:
        """
        Renames a file or directory, it stays in its directory.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the name is not a plain file name, if the path is the server root itself, or if the path
          is outside the server root.
        - NotFoundError: If the path does not exist.
        - ConflictError: If the name is taken, or if a directory would be overwritten.
        """
        ...

    @abstractmethod
    async def duplicate(self, *args: Any, **kwargs: Any) -> Any:
        """
        Copies files and directories next to the originals.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        ...

    @abstractmethod
    async def extract(self, *args: Any, **kwargs: Any) -> Any:
        """
        Extracts a ZIP archive that is already on the server.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, if an entry
          of the archive points outside the destination, or if an entry of the archive has a name that is not allowed.
        - NotFoundError: If the file does not exist, if the path is not a file, or if the destination is not a
          directory.
        - ConflictError: If the archive is damaged or is not a ZIP file, if the archive has too many entries, if the
          path already exists, or if the content is too large.
        """
        ...

    @abstractmethod
    async def delete(self, *args: Any, **kwargs: Any) -> Any:
        """
        Deletes files and directories with everything inside.

        Parameters:
        - *args: Positional arguments.
        - **kwargs: Keyword arguments.

        Returns:
        - Any: Response of the endpoint.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        ...