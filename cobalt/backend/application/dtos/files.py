#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from datetime import datetime
from typing import Optional, List, Tuple, AsyncIterable

from pydantic import ConfigDict

from domain.enums import FileTypeEnum
from application.dtos.base import BaseDto


class FileDto(BaseDto):
    """
    File or directory of a server. The path starts at the server root; `format` and `size` are None for a directory.
    """
    name: str
    path: str
    type: FileTypeEnum
    format: Optional[str] = None
    size: Optional[int] = None
    modified_at: datetime

class FilesListDto(BaseDto):
    """
    Content of one directory with the number of its files and directories.
    """
    files: List[FileDto]
    path: str
    total_files: int
    total_directories: int

class FileContentDto(BaseDto):
    """
    Text file opened in the editor.
    """
    path: str
    name: str
    format: Optional[str] = None
    size: int
    content: str
    modified_at: datetime

class FilesGetListDto(BaseDto):
    """
    Directory to list, see :meth:`AbstractFilesService.get_list`.
    """
    path: str = "/"

class FileGetContentDto(BaseDto):
    """
    File to open, see :meth:`AbstractFilesService.get_content`.
    """
    path: str

class FilesMoveDto(BaseDto):
    """
    Files and directories to move and their new directory, see :meth:`AbstractFilesService.move`.
    """
    paths: List[str]
    destination_path: str

class FileRenameDto(BaseDto):
    """
    New name of a file or directory. An existing file with this name is replaced only with `overwrite`, see
    :meth:`AbstractFilesService.rename`.
    """
    path: str
    name: str
    overwrite: bool = False

class FilesDuplicateDto(BaseDto):
    """
    Files and directories to copy, see :meth:`AbstractFilesService.duplicate`.
    """
    paths: List[str]

class FilesDeleteDto(BaseDto):
    """
    Files and directories to delete, see :meth:`AbstractFilesService.delete`.
    """
    paths: List[str]

class FilesDownloadDto(BaseDto):
    """
    Files and directories to pack into one archive, see :meth:`AbstractFilesService.download`.
    """
    paths: List[str]

class FileSaveContentDto(BaseDto):
    """
    New text of an existing file, see :meth:`AbstractFilesService.save_content`.
    """
    path: str
    content: str

class FileCreateDto(BaseDto):
    """
    File or directory to create, see :meth:`AbstractFilesService.create`.
    """
    path: str
    type: FileTypeEnum
    content: Optional[str] = None

class FilesUploadDto(BaseDto):
    """
    Uploaded files as streams of chunks, so they are never held in memory as a whole. See
    :meth:`AbstractFilesService.upload`.
    """
    # Added to the settings inherited from the base class.
    model_config = ConfigDict(
        arbitrary_types_allowed=True
    )

    path: str
    files: List[Tuple[str, AsyncIterable[bytes]]]

class FilesExtractDto(BaseDto):
    """
    Archive to extract and the directory for its content, see :meth:`AbstractFilesService.extract`.
    """
    path: str
    destination_path: Optional[str] = None