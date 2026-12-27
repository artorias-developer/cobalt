#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import abstractmethod, ABC
from typing import AsyncIterable

from application.dtos import (
    FilesListDto,
    FileContentDto,
    FilesGetListDto,
    FileGetContentDto,
    FilesMoveDto,
    FileRenameDto,
    FilesDuplicateDto,
    FilesDeleteDto,
    FilesDownloadDto,
    FileSaveContentDto,
    FileCreateDto,
    FilesUploadDto,
    FilesExtractDto
)


class AbstractFilesService(ABC):
    """
    Files of the game servers. Implemented by :class:`FilesService`.
    """

    @abstractmethod
    async def get_list(
        self,
        server_id: int,
        dto: FilesGetListDto
    ) -> FilesListDto:
        """
        Lists a directory, directories first.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesGetListDto`.

        Returns:
        - FilesListDto: :class:`FilesListDto` that was found.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the path does not exist, or if the path is not a directory.
        """
        ...

    @abstractmethod
    async def get_content(
        self,
        server_id: int,
        dto: FileGetContentDto
    ) -> FileContentDto:
        """
        Reads a text file for the editor.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FileGetContentDto`.

        Returns:
        - FileContentDto: :class:`FileContentDto` that was found.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the file does not exist, or if the path is not a file.
        - ConflictError: If the file is too large for the editor.
        """
        ...

    @abstractmethod
    async def save_content(
        self,
        server_id: int,
        dto: FileSaveContentDto
    ) -> None:
        """
        Replaces the text of an existing file.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FileSaveContentDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the file does not exist, or if the path is not a file.
        - ConflictError: If the file is not UTF-8 text, or if the file is too large for the editor.
        """
        ...

    @abstractmethod
    async def create(
        self,
        server_id: int,
        dto: FileCreateDto
    ) -> None:
        """
        Creates a file or a directory.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FileCreateDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - ConflictError: If the path already exists.
        """
        ...

    @abstractmethod
    async def upload(
        self,
        server_id: int,
        dto: FilesUploadDto
    ) -> None:
        """
        Uploads files to a directory. They are read in chunks and never held in memory as a whole.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesUploadDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path is not a directory, or if the path does not exist.
        - ConflictError: If a directory has the name of an uploaded file.
        """
        ...

    @abstractmethod
    async def download(
        self,
        server_id: int,
        dto: FilesDownloadDto
    ) -> AsyncIterable[bytes]:
        """
        Packs files and directories into a ZIP archive while it is being sent, so no temporary file is needed.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesDownloadDto`.

        Returns:
        - AsyncIterable: Zip archive byte chunks.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        ...

    @abstractmethod
    async def move(
        self,
        server_id: int,
        dto: FilesMoveDto
    ) -> None:
        """
        Moves files and directories to another directory. It stops at the first name that is taken there, what was moved
        before stays moved.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesMoveDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the destination does not exist, if the destination is not a directory, or if the path does
          not exist.
        - ConflictError: If a directory would be moved into itself, or if the name is taken.
        """
        ...

    @abstractmethod
    async def rename(
        self,
        server_id: int,
        dto: FileRenameDto
    ) -> None:
        """
        Renames a file or directory, it stays in its directory.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FileRenameDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the name is not a plain file name, if the path is the server root itself, or if the path
          is outside the server root.
        - NotFoundError: If the path does not exist.
        - ConflictError: If the name is taken, or if a directory would be overwritten.
        """
        ...

    @abstractmethod
    async def duplicate(
        self,
        server_id: int,
        dto: FilesDuplicateDto
    ) -> None:
        """
        Copies files and directories next to the originals.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesDuplicateDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        ...

    @abstractmethod
    async def extract(
        self,
        server_id: int,
        dto: FilesExtractDto
    ) -> None:
        """
        Extracts a ZIP archive that is already on the server.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesExtractDto`.

        Returns:
        - None.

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
    async def delete(
        self,
        server_id: int,
        dto: FilesDeleteDto
    ) -> None:
        """
        Deletes files and directories with everything inside.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesDeleteDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        ...