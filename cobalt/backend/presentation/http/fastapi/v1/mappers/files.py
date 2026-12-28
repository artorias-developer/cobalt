#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List, AsyncGenerator

from fastapi import UploadFile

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
from presentation.contracts.http.mappers import AbstractFilesRouterMapper
from presentation.http.fastapi.v1.schemas import (
    FileSchema,
    FilesGetListSchema,
    FilesListSchema,
    FileGetContentSchema,
    FileContentSchema,
    FilesMoveSchema,
    FileRenameSchema,
    FilesDuplicateSchema,
    FilesDeleteSchema,
    FilesDownloadSchema,
    FileSaveContentSchema,
    FileCreateSchema,
    FilesExtractSchema
)


class FilesRouterMapper(AbstractFilesRouterMapper):
    """
    Converts the files between DTOs and schemas of the API.
    """
    _UPLOAD_CHUNK_SIZE = 128 * 1024

    def dto_to_schema(
        self,
        dto: FileDto
    ) -> FileSchema:
        """
        Converts :class:`FileDto` to :class:`FileSchema`.

        Parameters:
        - dto: :class:`FileDto`.

        Returns:
        - FileSchema: :class:`FileSchema` with the same data.
        """
        return FileSchema(
            name=dto.name,
            path=dto.path,
            type=dto.type,
            format=dto.format,
            size=dto.size,
            modified_at=dto.modified_at
        )

    def list_dto_to_schema(
        self,
        dto: FilesListDto
    ) -> FilesListSchema:
        """
        Converts :class:`FilesListDto` to :class:`FilesListSchema`.

        Parameters:
        - dto: :class:`FilesListDto`.

        Returns:
        - FilesListSchema: :class:`FilesListSchema` with the same data.
        """
        return FilesListSchema(
            files=[
                self.dto_to_schema(file)
                for file in dto.files
            ],
            path=dto.path,
            total_files=dto.total_files,
            total_directories=dto.total_directories
        )

    def content_dto_to_schema(
        self,
        dto: FileContentDto
    ) -> FileContentSchema:
        """
        Converts :class:`FileContentDto` to :class:`FileContentSchema`.

        Parameters:
        - dto: :class:`FileContentDto`.

        Returns:
        - FileContentSchema: :class:`FileContentSchema` with the same data.
        """
        return FileContentSchema(
            path=dto.path,
            name=dto.name,
            format=dto.format,
            size=dto.size,
            content=dto.content,
            modified_at=dto.modified_at
        )

    def get_list_schema_to_dto(
        self,
        schema: FilesGetListSchema
    ) -> FilesGetListDto:
        """
        Converts :class:`FilesGetListSchema` to :class:`FilesGetListDto`.

        Parameters:
        - schema: :class:`FilesGetListSchema`.

        Returns:
        - FilesGetListDto: :class:`FilesGetListDto` with the same data.
        """
        return FilesGetListDto(
            path=schema.path
        )

    def get_content_schema_to_dto(
        self,
        schema: FileGetContentSchema
    ) -> FileGetContentDto:
        """
        Converts :class:`FileGetContentSchema` to :class:`FileGetContentDto`.

        Parameters:
        - schema: :class:`FileGetContentSchema`.

        Returns:
        - FileGetContentDto: :class:`FileGetContentDto` with the same data.
        """
        return FileGetContentDto(
            path=schema.path
        )

    def save_content_schema_to_dto(
        self,
        schema: FileSaveContentSchema
    ) -> FileSaveContentDto:
        """
        Converts :class:`FileSaveContentSchema` to :class:`FileSaveContentDto`.

        Parameters:
        - schema: :class:`FileSaveContentSchema`.

        Returns:
        - FileSaveContentDto: :class:`FileSaveContentDto` with the same data.
        """
        return FileSaveContentDto(
            path=schema.path,
            content=schema.content
        )

    def create_schema_to_dto(
        self,
        schema: FileCreateSchema
    ) -> FileCreateDto:
        """
        Converts :class:`FileCreateSchema` to :class:`FileCreateDto`.

        Parameters:
        - schema: :class:`FileCreateSchema`.

        Returns:
        - FileCreateDto: :class:`FileCreateDto` with the same data.
        """
        return FileCreateDto(
            path=schema.path,
            type=schema.type,
            content=schema.content
        )

    @staticmethod
    async def _iter_chunks(
        file: UploadFile,
        chunk_size: int
    ) -> AsyncGenerator[bytes, None]:
        """
        Reads an uploaded file in chunks, so it is never held in memory as a whole.

        Parameters:
        - file: Uploaded file.
        - chunk_size: Chunk size in bytes.

        Returns:
        - AsyncGenerator[bytes, None]: File chunks.
        """
        while chunk := await file.read(chunk_size):
            yield chunk

    async def upload_schema_to_dto(
        self,
        path: str,
        files: List[UploadFile]
    ) -> FilesUploadDto:
        """
        Converts upload request parameters to :class:`FilesUploadDto` object.

        Parameters:
        - path: Destination directory path.
        - files: Uploaded files.

        Returns:
        - FilesUploadDto: :class:`FilesUploadDto` object with the files as chunk streams.
        """
        return FilesUploadDto(
            path=path,
            files=[
                (file.filename or "", self._iter_chunks(file, self._UPLOAD_CHUNK_SIZE))
                for file in files
            ]
        )

    def download_schema_to_dto(
        self,
        schema: FilesDownloadSchema
    ) -> FilesDownloadDto:
        """
        Converts :class:`FilesDownloadSchema` to :class:`FilesDownloadDto`.

        Parameters:
        - schema: :class:`FilesDownloadSchema`.

        Returns:
        - FilesDownloadDto: :class:`FilesDownloadDto` with the same data.
        """
        return FilesDownloadDto(
            paths=schema.paths
        )

    def move_schema_to_dto(
        self,
        schema: FilesMoveSchema
    ) -> FilesMoveDto:
        """
        Converts :class:`FilesMoveSchema` to :class:`FilesMoveDto`.

        Parameters:
        - schema: :class:`FilesMoveSchema`.

        Returns:
        - FilesMoveDto: :class:`FilesMoveDto` with the same data.
        """
        return FilesMoveDto(
            paths=schema.paths,
            destination_path=schema.destination_path
        )

    def rename_schema_to_dto(
        self,
        schema: FileRenameSchema
    ) -> FileRenameDto:
        """
        Converts :class:`FileRenameSchema` to :class:`FileRenameDto`.

        Parameters:
        - schema: :class:`FileRenameSchema`.

        Returns:
        - FileRenameDto: :class:`FileRenameDto` with the same data.
        """
        return FileRenameDto(
            path=schema.path,
            name=schema.name,
            overwrite=schema.overwrite
        )

    def duplicate_schema_to_dto(
        self,
        schema: FilesDuplicateSchema
    ) -> FilesDuplicateDto:
        """
        Converts :class:`FilesDuplicateSchema` to :class:`FilesDuplicateDto`.

        Parameters:
        - schema: :class:`FilesDuplicateSchema`.

        Returns:
        - FilesDuplicateDto: :class:`FilesDuplicateDto` with the same data.
        """
        return FilesDuplicateDto(
            paths=schema.root
        )

    def extract_schema_to_dto(
        self,
        schema: FilesExtractSchema
    ) -> FilesExtractDto:
        """
        Converts :class:`FilesExtractSchema` to :class:`FilesExtractDto`.

        Parameters:
        - schema: :class:`FilesExtractSchema`.

        Returns:
        - FilesExtractDto: :class:`FilesExtractDto` with the same data.
        """
        return FilesExtractDto(
            path=schema.path,
            destination_path=schema.destination_path
        )

    def delete_schema_to_dto(
        self,
        schema: FilesDeleteSchema
    ) -> FilesDeleteDto:
        """
        Converts :class:`FilesDeleteSchema` to :class:`FilesDeleteDto`.

        Parameters:
        - schema: :class:`FilesDeleteSchema`.

        Returns:
        - FilesDeleteDto: :class:`FilesDeleteDto` with the same data.
        """
        return FilesDeleteDto(
            paths=schema.root
        )
