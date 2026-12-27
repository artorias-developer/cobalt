#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any

from application.dtos import (
    FileDto,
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


class AbstractFilesRouterMapper(ABC):
    """
    Converts the files between DTOs and schemas of the API. Implemented by :class:`FilesRouterMapper`.
    """

    @abstractmethod
    def dto_to_schema(
        self,
        dto: FileDto
    ) -> Any:
        """
        Converts :class:`FileDto` to a schema of the response.

        Parameters:
        - dto: :class:`FileDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def list_dto_to_schema(
        self,
        dto: FilesListDto
    ) -> Any:
        """
        Converts :class:`FilesListDto` to a schema of the response.

        Parameters:
        - dto: :class:`FilesListDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def content_dto_to_schema(
        self,
        dto: FileContentDto
    ) -> Any:
        """
        Converts :class:`FileContentDto` to a schema of the response.

        Parameters:
        - dto: :class:`FileContentDto`.

        Returns:
        - Any: Schema with the same data.
        """
        ...

    @abstractmethod
    def get_list_schema_to_dto(
        self,
        schema: Any
    ) -> FilesGetListDto:
        """
        Converts a schema to :class:`FilesGetListDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FilesGetListDto: :class:`FilesGetListDto` with the same data.
        """
        ...

    @abstractmethod
    def get_content_schema_to_dto(
        self,
        schema: Any
    ) -> FileGetContentDto:
        """
        Converts a schema to :class:`FileGetContentDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FileGetContentDto: :class:`FileGetContentDto` with the same data.
        """
        ...

    @abstractmethod
    def save_content_schema_to_dto(
        self,
        schema: Any
    ) -> FileSaveContentDto:
        """
        Converts a schema to :class:`FileSaveContentDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FileSaveContentDto: :class:`FileSaveContentDto` with the same data.
        """
        ...

    @abstractmethod
    def create_schema_to_dto(
        self,
        schema: Any
    ) -> FileCreateDto:
        """
        Converts a schema to :class:`FileCreateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FileCreateDto: :class:`FileCreateDto` with the same data.
        """
        ...

    @abstractmethod
    async def upload_schema_to_dto(
        self,
        path: str,
        files: Any
    ) -> FilesUploadDto:
        """
        Converts upload request parameters to :class:`FilesUploadDto` object.

        Parameters:
        - path: Destination directory path.
        - files: Uploaded files.

        Returns:
        - FilesUploadDto: :class:`FilesUploadDto` with the same data.
        """
        ...

    @abstractmethod
    def download_schema_to_dto(
        self,
        schema: Any
    ) -> FilesDownloadDto:
        """
        Converts a schema to :class:`FilesDownloadDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FilesDownloadDto: :class:`FilesDownloadDto` with the same data.
        """
        ...

    @abstractmethod
    def move_schema_to_dto(
        self,
        schema: Any
    ) -> FilesMoveDto:
        """
        Converts a schema to :class:`FilesMoveDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FilesMoveDto: :class:`FilesMoveDto` with the same data.
        """
        ...

    @abstractmethod
    def rename_schema_to_dto(
        self,
        schema: Any
    ) -> FileRenameDto:
        """
        Converts a schema to :class:`FileRenameDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FileRenameDto: :class:`FileRenameDto` with the same data.
        """
        ...

    @abstractmethod
    def duplicate_schema_to_dto(
        self,
        schema: Any
    ) -> FilesDuplicateDto:
        """
        Converts a schema to :class:`FilesDuplicateDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FilesDuplicateDto: :class:`FilesDuplicateDto` with the same data.
        """
        ...

    @abstractmethod
    def extract_schema_to_dto(
        self,
        schema: Any
    ) -> FilesExtractDto:
        """
        Converts a schema to :class:`FilesExtractDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FilesExtractDto: :class:`FilesExtractDto` with the same data.
        """
        ...

    @abstractmethod
    def delete_schema_to_dto(
        self,
        schema: Any
    ) -> FilesDeleteDto:
        """
        Converts a schema to :class:`FilesDeleteDto`.

        Parameters:
        - schema: Validated data of the request.

        Returns:
        - FilesDeleteDto: :class:`FilesDeleteDto` with the same data.
        """
        ...
