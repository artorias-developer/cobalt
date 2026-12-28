#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import List

from fastapi import APIRouter, Response, status, Depends, Body, Form, Query, File, UploadFile
from fastapi.responses import StreamingResponse

from domain.enums import PermissionEnum
from application.contracts.services import (
    AbstractFilesService,
    AbstractAuthService
)
from presentation.contracts.http.routers import AbstractHttpFilesRouter
from presentation.contracts.http.mappers import AbstractFilesRouterMapper
from presentation.http.fastapi.v1.routers import HttpBaseRouter
from presentation.http.fastapi.v1.schemas import (
    FilesGetListSchema,
    FilesListSchema,
    FileGetContentSchema,
    FileContentSchema,
    FilesMoveSchema,
    FileRenameSchema,
    FileSaveContentSchema,
    FilesDuplicateSchema,
    FilesDeleteSchema,
    FilesDownloadSchema,
    FileCreateSchema,
    FilesExtractSchema
)


class HttpFilesRouter(AbstractHttpFilesRouter, HttpBaseRouter):
    """
    HTTP endpoints of the files. The router checks the permissions and converts the data, the work is done by
    :class:`AbstractFilesService`.
    """
    router: APIRouter
    files_service: AbstractFilesService
    files_mapper: AbstractFilesRouterMapper

    def __init__(
        self,
        router: APIRouter,
        files_service: AbstractFilesService,
        files_mapper: AbstractFilesRouterMapper,
        auth_service: AbstractAuthService
    ):
        HttpBaseRouter.__init__(self, auth_service)

        self.router = router
        self.files_service = files_service
        self.files_mapper = files_mapper

    def register(self) -> None:
        """
        Registers the handlers of this class.

        Parameters:
        - None.

        Returns:
        - None.
        """
        router = APIRouter(
            prefix="/servers/{server_id}/files",
            tags=["Files"],
            dependencies=[
                Depends(self.session_required)
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.get_list,
            methods=["GET"],
            operation_id="files_get_list",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/content",
            endpoint=self.get_content,
            methods=["GET"],
            operation_id="files_get_content",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_VIEW
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/content",
            endpoint=self.save_content,
            methods=["PUT"],
            operation_id="files_save_content",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.create,
            methods=["POST"],
            operation_id="files_create",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_CREATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/upload",
            endpoint=self.upload,
            methods=["POST"],
            operation_id="files_upload",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_UPLOAD
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/download",
            endpoint=self.download,
            methods=["POST"],
            operation_id="files_download",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_DOWNLOAD
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/move",
            endpoint=self.move,
            methods=["POST"],
            operation_id="files_move",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/rename",
            endpoint=self.rename,
            methods=["POST"],
            operation_id="files_rename",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_UPDATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/duplicate",
            endpoint=self.duplicate,
            methods=["POST"],
            operation_id="files_duplicate",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_CREATE
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/extract",
            endpoint=self.extract,
            methods=["POST"],
            operation_id="files_extract",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_EXTRACT
                    ]
                ))
            ]
        )

        router.add_api_route(
            path="/",
            endpoint=self.delete,
            methods=["DELETE"],
            operation_id="files_delete",
            dependencies=[
                Depends(self.one_of_permissions_required(
                    permissions=[
                        PermissionEnum.SERVER_FILES_DELETE
                    ]
                ))
            ]
        )

        self.router.include_router(router)

    async def get_list(
        self,
        server_id: int,
        schema: FilesGetListSchema = Depends()
    ) -> FilesListSchema:
        """
        Lists a directory, directories first. See :meth:`AbstractFilesService.get_list`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FilesGetListSchema`.

        Returns:
        - FilesListSchema: :class:`FilesListSchema` that was found.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the path does not exist, or if the path is not a directory.
        """
        request_dto = self.files_mapper.get_list_schema_to_dto(
            schema=schema
        )

        response_dto = await self.files_service.get_list(
            server_id=server_id,
            dto=request_dto
        )

        return self.files_mapper.list_dto_to_schema(
            dto=response_dto
        )

    async def get_content(
        self,
        server_id: int,
        schema: FileGetContentSchema = Depends()
    ) -> FileContentSchema:
        """
        Reads a text file for the editor. See :meth:`AbstractFilesService.get_content`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FileGetContentSchema`.

        Returns:
        - FileContentSchema: :class:`FileContentSchema` that was found.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the file does not exist, or if the path is not a file.
        - ConflictError: If the file is too large for the editor.
        """
        request_dto = self.files_mapper.get_content_schema_to_dto(
            schema=schema
        )

        response_dto = await self.files_service.get_content(
            server_id=server_id,
            dto=request_dto
        )

        return self.files_mapper.content_dto_to_schema(
            dto=response_dto
        )

    async def save_content(
        self,
        server_id: int,
        schema: FileSaveContentSchema = Body(...)
    ) -> Response:
        """
        Replaces the text of an existing file. See :meth:`AbstractFilesService.save_content`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FileSaveContentSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the file does not exist, or if the path is not a file.
        - ConflictError: If the file is not UTF-8 text, or if the file is too large for the editor.
        """
        request_dto = self.files_mapper.save_content_schema_to_dto(
            schema=schema
        )

        await self.files_service.save_content(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def create(
        self,
        server_id: int,
        schema: FileCreateSchema = Body(...)
    ) -> Response:
        """
        Creates a file or a directory. See :meth:`AbstractFilesService.create`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FileCreateSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - ConflictError: If the path already exists.
        """
        request_dto = self.files_mapper.create_schema_to_dto(
            schema=schema
        )

        await self.files_service.create(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def upload(
        self,
        server_id: int,
        path: str = Query(...),
        files: List[UploadFile] = File(...)
    ) -> Response:
        """
        Uploads files to a directory. They are read in chunks and never held in memory as a whole. See
        :meth:`AbstractFilesService.upload`.

        Parameters:
        - server_id: ID of the server.
        - path: Destination directory path.
        - files: Uploaded files.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path is not a directory, or if the path does not exist.
        - ConflictError: If a directory has the name of an uploaded file.
        """
        request_dto = await self.files_mapper.upload_schema_to_dto(
            path=path,
            files=files
        )

        await self.files_service.upload(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def download(
        self,
        server_id: int,
        schema: FilesDownloadSchema = Form(...)
    ) -> StreamingResponse:
        """
        Downloads files and directories as one ZIP archive. See :meth:`AbstractFilesService.download`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FilesDownloadSchema`.

        Returns:
        - StreamingResponse: Zip archive stream.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        request_dto = self.files_mapper.download_schema_to_dto(
            schema=schema
        )

        stream = await self.files_service.download(
            server_id=server_id,
            dto=request_dto
        )

        return StreamingResponse(
            content=stream,
            media_type="application/zip",
            headers={
                "Content-Disposition": f"attachment; filename=server_{server_id}_files.zip"
            }
        )

    async def move(
        self,
        server_id: int,
        schema: FilesMoveSchema = Body(...)
    ) -> Response:
        """
        Moves files and directories to another directory. It stops at the first name that is taken there, what was moved
        before stays moved. See :meth:`AbstractFilesService.move`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FilesMoveSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the destination does not exist, if the destination is not a directory, or if the path does
          not exist.
        - ConflictError: If a directory would be moved into itself, or if the name is taken.
        """
        request_dto = self.files_mapper.move_schema_to_dto(
            schema=schema
        )

        await self.files_service.move(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def rename(
        self,
        server_id: int,
        schema: FileRenameSchema = Body(...)
    ) -> Response:
        """
        Renames a file or directory, it stays in its directory. See :meth:`AbstractFilesService.rename`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FileRenameSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the name is not a plain file name, if the path is the server root itself, or if the path
          is outside the server root.
        - NotFoundError: If the path does not exist.
        - ConflictError: If the name is taken, or if a directory would be overwritten.
        """
        request_dto = self.files_mapper.rename_schema_to_dto(
            schema=schema
        )

        await self.files_service.rename(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def duplicate(
        self,
        server_id: int,
        schema: FilesDuplicateSchema = Body(...)
    ) -> Response:
        """
        Copies files and directories next to the originals. See :meth:`AbstractFilesService.duplicate`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FilesDuplicateSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        request_dto = self.files_mapper.duplicate_schema_to_dto(
            schema=schema
        )

        await self.files_service.duplicate(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def extract(
        self,
        server_id: int,
        schema: FilesExtractSchema = Body(...)
    ) -> Response:
        """
        Extracts a ZIP archive that is already on the server. See :meth:`AbstractFilesService.extract`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FilesExtractSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, if an entry
          of the archive points outside the destination, or if an entry of the archive has a name that is not allowed.
        - NotFoundError: If the file does not exist, if the path is not a file, or if the destination is not a
          directory.
        - ConflictError: If the archive is damaged or is not a ZIP file, if the archive has too many entries, if the
          path already exists, or if the content is too large.
        """
        request_dto = self.files_mapper.extract_schema_to_dto(
            schema=schema
        )

        await self.files_service.extract(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    async def delete(
        self,
        server_id: int,
        schema: FilesDeleteSchema = Body(...)
    ) -> Response:
        """
        Deletes files and directories with everything inside. See :meth:`AbstractFilesService.delete`.

        Parameters:
        - server_id: ID of the server.
        - schema: :class:`FilesDeleteSchema`.

        Returns:
        - Response: Empty response with the status 204.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        request_dto = self.files_mapper.delete_schema_to_dto(
            schema=schema
        )

        await self.files_service.delete(
            server_id=server_id,
            dto=request_dto
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )