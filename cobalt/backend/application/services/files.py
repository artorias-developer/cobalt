#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import to_thread
from contextlib import suppress
from datetime import datetime, timezone
from functools import partial
from os import O_EXCL, O_NOFOLLOW, fchmod, fchown, open as open_descriptor, scandir, stat_result
from pathlib import Path, PurePosixPath
from secrets import token_hex
from stat import S_IMODE, S_ISDIR, S_ISREG
from typing import List, AsyncIterable, Optional, Tuple

from aioshutil import copytree, rmtree, move, copy2
from aiofiles import os, open

from domain.enums import FileTypeEnum
from domain.exceptions import (
    NotFoundError,
    ConflictError,
    PermissionsError
)
from application.contracts.managers import AbstractArchivesManager
from application.contracts.services import AbstractFilesService
from application.clients.containers.shared import ContainerConstants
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


class FilesService(AbstractFilesService):
    """
    Files of the game servers. Every path from a request is resolved inside the server root first, so nothing outside it
    can be read or changed.
    """
    _MAX_FILE_READ_SIZE = 1 * 1024 * 1024
    _NEW_FILE_MODE = 0o666
    _TEMPORARY_FILE_NAME = ".cobalt-{token}.tmp"

    app_containers_dir: Path
    archives_manager: AbstractArchivesManager

    def __init__(
        self,
        app_containers_dir: Path,
        archives_manager: AbstractArchivesManager
    ):
        self.app_containers_dir = app_containers_dir
        self.archives_manager = archives_manager

    def _get_server_root(
        self,
        server_id: int
    ) -> Path:
        """
        Returns the resolved absolute root path for the given server container.

        Parameters:
        - server_id: ID of the server.

        Returns:
        - Path: Resolved absolute root path.
        """
        container_name = ContainerConstants.SERVER_RUNTIME_KEY.format(
            server_id=server_id
        )

        return (self.app_containers_dir / container_name).resolve()

    def _resolve_path(
        self,
        server_id: int,
        relative_path: str,
        allow_root: bool = True
    ) -> Path:
        """
        Resolves and validates that the given relative path stays within the server root.

        Parameters:
        - server_id: ID of the server.
        - relative_path: Relative path from the server root.
        - allow_root: Whether the server root itself is an acceptable result.

        Returns:
        - Path: Resolved absolute path.

        Raises:
        - PermissionsError: If the path escapes the server root (or is the root when not allowed).
        """
        root = self._get_server_root(server_id)
        resolved = (root / relative_path.lstrip("/")).resolve()

        if not resolved.is_relative_to(root):
            raise PermissionsError("Access outside the server root is not allowed")

        if not allow_root and resolved == root:
            raise PermissionsError("Operation on the server root is not allowed")

        return resolved

    def _resolve_entry_path(
        self,
        server_id: int,
        relative_path: str
    ) -> Path:
        """
        Resolves the parent directory of the given relative path and keeps the last component as it is.

        Operations on an entry itself (delete, rename, move, duplicate) use this path, so a symbolic link is handled as
        the link and never as its target. The parent must stay within the server root and the entry can never be the
        root itself.

        Parameters:
        - server_id: ID of the server.
        - relative_path: Relative path from the server root.

        Returns:
        - Path: Absolute path of the entry.

        Raises:
        - PermissionsError: If the parent escapes the server root, the path is the root or its last component is not a
          plain name.
        """
        relative = PurePosixPath("/" + relative_path.lstrip("/"))

        if not relative.name:
            raise PermissionsError("Operation on the server root is not allowed")

        self._validate_name(relative.name)

        parent = self._resolve_path(server_id, str(relative.parent))

        return parent / relative.name

    @staticmethod
    def _open_temporary_file(
        file_path: str,
        flags: int,
        replaced_stat: Optional[stat_result]
    ) -> int:
        """
        Creates a temporary file with the mode and the owner of the file it is going to replace.

        Used as the `opener` of `open`. It never opens an existing file or follows a symbolic link. Without a file to
        replace it gets the same mode as with plain `open` (0o666 minus the umask).

        Parameters:
        - file_path: File path.
        - flags: Flags from `open`.
        - replaced_stat: Stat of the file to replace, None for a new file.

        Returns:
        - int: File descriptor.
        """
        descriptor = open_descriptor(file_path, flags | O_EXCL | O_NOFOLLOW, FilesService._NEW_FILE_MODE)

        if replaced_stat is not None:
            # Only root can give a file to another user.
            with suppress(PermissionError):
                fchown(descriptor, replaced_stat.st_uid, replaced_stat.st_gid)

            # After fchown, which clears the setuid and setgid bits.
            with suppress(PermissionError):
                fchmod(descriptor, S_IMODE(replaced_stat.st_mode))

        return descriptor

    async def _write_file(
        self,
        target: Path,
        chunks: AsyncIterable[bytes]
    ) -> None:
        """
        Writes a file through a temporary file in the same directory, which replaces the target only when everything is
        written: an interrupted write leaves the old file untouched. An existing symbolic link is replaced, never
        written through.

        Parameters:
        - target: Absolute path of the file.
        - chunks: Content of the file.

        Returns:
        - None.
        """
        try:
            target_stat = await os.stat(target, follow_symlinks=False)
        except FileNotFoundError:
            target_stat = None

        replaced_stat = target_stat if target_stat and S_ISREG(target_stat.st_mode) else None
        temporary = target.parent / self._TEMPORARY_FILE_NAME.format(token=token_hex(8))

        try:
            async with open(
                temporary,
                mode="wb",
                opener=partial(self._open_temporary_file, replaced_stat=replaced_stat)
            ) as file:
                async for chunk in chunks:
                    await file.write(chunk)

            await os.replace(temporary, target)
        finally:
            # Still there only if the write was interrupted.
            with suppress(FileNotFoundError):
                await os.unlink(temporary)

    @staticmethod
    def _validate_name(
        name: str
    ) -> None:
        """
        Validates that the given value is a plain file or directory name (no separators, no traversal components).

        Parameters:
        - name: File or directory name.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the name is not a plain name.
        """
        if (
            not name
            or name in (".", "..")
            or "/" in name
            or "\\" in name
            or "\0" in name
            or Path(name).name != name
        ):
            raise PermissionsError("Invalid file name")

    @staticmethod
    def _get_format(
        file_path: Path
    ) -> Optional[str]:
        """
        Returns the file extension without the leading dot, or None for directories.

        Parameters:
        - file_path: Path of the file.

        Returns:
        - str: File extension.
        """
        suffix = file_path.suffix

        if not suffix:
            return None

        return suffix.lstrip(".")

    async def _collect_paths(
        self,
        server_id: int,
        relative_paths: List[str],
        follow_symlinks: bool = False
    ) -> List[Path]:
        """
        Resolves and validates that all given relative paths exist. The server root itself is not accepted.

        Parameters:
        - server_id: ID of the server.
        - relative_paths: List of relative paths to resolve.
        - follow_symlinks: Resolve symbolic links to their targets (reading content); by default the entries themselves
          are returned (changing entries), see :meth:`_resolve_entry_path`.

        Returns:
        - List: List of absolute paths.

        Raises:
        - NotFoundError: If any path does not exist.
        - PermissionsError: If any path is outside the root or is the root itself.
        """
        paths = []

        for relative_path in relative_paths:
            if follow_symlinks:
                target = self._resolve_path(server_id, relative_path, allow_root=False)
                exists = await os.path.exists(target)
            else:
                target = self._resolve_entry_path(server_id, relative_path)
                exists = await os.path.islink(target) or await os.path.exists(target)

            if not exists:
                raise NotFoundError('Path "{path}" not found', path=relative_path)

            paths.append(target)

        return paths

    @staticmethod
    def _scan_directory(
        target: Path
    ) -> List[Tuple[Path, stat_result, bool]]:
        """
        Lists a directory with the stat of every entry; blocking, run it in a worker thread.

        Entries are stat'ed through `DirEntry.stat()` (symlinks followed). A link to a missing file or to itself is listed
        as a file with its own stat, so it can be seen and deleted; entries that vanish are skipped.

        Parameters:
        - target: Directory path.

        Returns:
        - List: (entry path, stat result, is directory) tuples.

        Raises:
        - FileNotFoundError: If the directory does not exist.
        - NotADirectoryError: If the path is not a directory.
        """
        entries = []

        with scandir(target) as iterator:
            for entry in iterator:
                try:
                    entry_stat = entry.stat()
                except OSError:
                    try:
                        entry_stat = entry.stat(follow_symlinks=False)
                    except OSError:
                        continue

                entries.append((Path(entry.path), entry_stat, S_ISDIR(entry_stat.st_mode)))

        return entries

    async def get_list(
        self,
        server_id: int,
        dto: FilesGetListDto
    ) -> FilesListDto:
        """
        Lists a directory, directories first.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FilesListDto`.

        Returns:
        - FilesListDto: :class:`FilesListDto` that was found.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - NotFoundError: If the path does not exist, or if the path is not a directory.
        """
        root = self._get_server_root(server_id)
        target = self._resolve_path(server_id, dto.path)

        try:
            entries = await to_thread(
                self._scan_directory,
                target
            )
        except FileNotFoundError as error:
            raise NotFoundError('Path "{path}" not found', path=dto.path) from error
        except NotADirectoryError as error:
            raise NotFoundError('Path "{path}" is not a directory', path=dto.path) from error

        entries.sort(key=lambda t: (not t[2], t[0].name.lower()))

        files = []
        total_files = 0
        total_directories = 0

        for entry_path, stat, is_dir in entries:
            relative = "/" + str(entry_path.relative_to(root))

            files.append(FileDto(
                name=entry_path.name,
                path=relative,
                type=FileTypeEnum.DIRECTORY if is_dir else FileTypeEnum.FILE,
                format=None if is_dir else self._get_format(entry_path),
                size=None if is_dir else stat.st_size,
                modified_at=datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)
            ))

            if is_dir:
                total_directories += 1
            else:
                total_files += 1

        return FilesListDto(
            files=files,
            path=dto.path,
            total_files=total_files,
            total_directories=total_directories
        )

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
        root = self._get_server_root(server_id)
        target = self._resolve_path(server_id, dto.path)

        try:
            stat = await os.stat(target)
        except FileNotFoundError as error:
            raise NotFoundError('File "{path}" not found', path=dto.path) from error

        if not S_ISREG(stat.st_mode):
            raise NotFoundError('Path "{path}" is not a file', path=dto.path)

        if stat.st_size > self._MAX_FILE_READ_SIZE:
            raise ConflictError('File "{path}" exceeds the read limit', path=dto.path)

        try:
            async with open(target, mode="r", encoding="utf-8", errors="replace") as file:
                content = await file.read()
        except FileNotFoundError as error:
            raise NotFoundError('File "{path}" not found', path=dto.path) from error
        except IsADirectoryError as error:
            raise NotFoundError('Path "{path}" is not a file', path=dto.path) from error

        return FileContentDto(
            path="/" + str(target.relative_to(root)),
            name=target.name,
            format=self._get_format(target),
            size=stat.st_size,
            content=content,
            modified_at=datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)
        )

    async def save_content(
        self,
        server_id: int,
        dto: FileSaveContentDto
    ) -> None:
        """
        Saves the content of an existing file. Does not create the file if it is missing.

        The line endings of the file are kept. A file that is not UTF-8 text is not saved: its content was already
        damaged when it was read for the editor.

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
        target = self._resolve_path(server_id, dto.path)

        try:
            stat = await os.stat(target)

            if not S_ISREG(stat.st_mode):
                raise NotFoundError('Path "{path}" is not a file', path=dto.path)

            if stat.st_size > self._MAX_FILE_READ_SIZE:
                raise ConflictError('File "{path}" exceeds the read limit', path=dto.path)

            async with open(target, mode="rb") as file:
                old_content = (await file.read()).decode("utf-8")
        except FileNotFoundError as error:
            raise NotFoundError('File "{path}" not found', path=dto.path) from error
        except UnicodeDecodeError as e:
            raise ConflictError('File "{path}" is not UTF-8 text and cannot be edited', path=dto.path) from e

        content = dto.content

        # The editor returns "\n" only. In a file with mixed line endings the more frequent one wins.
        if old_content.count("\r\n") * 2 > old_content.count("\n"):
            content = content.replace("\r\n", "\n").replace("\n", "\r\n")

        async def _chunks() -> AsyncIterable[bytes]:
            """
            Yields the whole text as one chunk for `_replace_file`.

            Parameters:
            - None.

            Returns:
            - None.
            """
            yield content.encode("utf-8")

        await self._write_file(
            target=target,
            chunks=_chunks()
        )

    async def create(
        self,
        server_id: int,
        dto: FileCreateDto
    ) -> None:
        """
        Creates a file with its parent directories, or a directory.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FileCreateDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, or if the path is the server root itself.
        - ConflictError: If the path already exists.
        """
        target = self._resolve_path(server_id, dto.path, allow_root=False)

        try:
            if dto.type == FileTypeEnum.DIRECTORY:
                await os.makedirs(target, exist_ok=False)
            else:
                await os.makedirs(target.parent, exist_ok=True)

                async with open(target, mode="x", encoding="utf-8") as file:
                    await file.write(dto.content or "")
        except (FileExistsError, NotADirectoryError) as error:
            raise ConflictError('Path "{path}" already exists', path=dto.path) from error

    async def upload(
        self,
        server_id: int,
        dto: FilesUploadDto
    ) -> None:
        """
        Uploads new files. Existing files with the same name are overwritten; an existing symbolic link is replaced by
        the uploaded file, never written through. An interrupted upload leaves the existing file untouched.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FileCreateDto`.

        Returns:
        - None.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path is not a directory, or if the path does not exist.
        - ConflictError: If a directory has the name of an uploaded file.
        """
        destination = self._resolve_path(server_id, dto.path)

        if not await os.path.isdir(destination):
            raise NotFoundError('Path "{path}" is not a directory', path=dto.path)

        for filename, _ in dto.files:
            self._validate_name(filename)

        for filename, chunks in dto.files:
            target = destination / filename

            if await os.path.isdir(target) and not await os.path.islink(target):
                raise ConflictError('Path "{name}" is a directory', name=filename)

            try:
                await self._write_file(
                    target=target,
                    chunks=chunks
                )
            except FileNotFoundError as error:
                raise NotFoundError('Path "{path}" not found', path=dto.path) from error
            except IsADirectoryError as error:
                raise ConflictError('Path "{name}" is a directory', name=filename) from error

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
        - AsyncGenerator: Zip archive byte chunks.

        Raises:
        - PermissionsError: If the path is outside the server root, if the path is the server root itself, or if the
          name is not a plain file name.
        - NotFoundError: If the path does not exist.
        """
        paths = await self._collect_paths(
            server_id=server_id,
            relative_paths=dto.paths,
            follow_symlinks=True
        )

        return await self.archives_manager.stream_zip(
            paths=paths
        )

    async def move(
        self,
        server_id: int,
        dto: FilesMoveDto
    ) -> None:
        """
        Moves files and directories to another directory. All names are checked first, so nothing is moved when one of
        them is taken there or when two of the sources have the same name.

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
        destination = self._resolve_path(server_id, dto.destination_path)

        if not await os.path.exists(destination):
            raise NotFoundError('Destination path "{path}" not found', path=dto.destination_path)

        if not await os.path.isdir(destination):
            raise NotFoundError('Destination path "{path}" is not a directory', path=dto.destination_path)

        sources = await self._collect_paths(
            server_id=server_id,
            relative_paths=dto.paths
        )

        for source in sources:
            if destination.is_relative_to(source):
                raise ConflictError('Directory "{name}" cannot be moved into itself', name=source.name)

        new_paths = set()

        for source in sources:
            new_path = destination / source.name

            if new_path in new_paths or await os.path.islink(new_path) or await os.path.exists(new_path):
                raise ConflictError('Name "{name}" is already in use', name=source.name)

            new_paths.add(new_path)

        for source in sources:
            try:
                await move(str(source), str(destination / source.name))
            except FileNotFoundError as error:
                raise NotFoundError('Path "{path}" not found', path=source.name) from error

    async def rename(
        self,
        server_id: int,
        dto: FileRenameDto
    ) -> None:
        """
        Renames a file or directory, it stays in its directory.

        Parameters:
        - server_id: ID of the server.
        - dto: :class:`FileRenameDto` object (dto.overwrite: replace an existing file with the new name, disabled by
          default; directories are never overwritten).

        Returns:
        - None.

        Raises:
        - PermissionsError: If the name is not a plain file name, if the path is the server root itself, or if the path
          is outside the server root.
        - NotFoundError: If the path does not exist.
        - ConflictError: If the name is taken, or if a directory would be overwritten.
        """
        self._validate_name(dto.name)

        target = self._resolve_entry_path(server_id, dto.path)
        destination = target.parent / dto.name

        if not (await os.path.islink(target) or await os.path.exists(target)):
            raise NotFoundError('Path "{path}" not found', path=dto.path)

        if destination == target:
            return

        try:
            if dto.overwrite:
                if await os.path.isdir(destination) and not await os.path.islink(destination):
                    raise ConflictError('Directory "{name}" cannot be overwritten', name=dto.name)

                await os.replace(target, destination)
            else:
                if await os.path.islink(destination) or await os.path.exists(destination):
                    raise ConflictError('Name "{name}" is already in use', name=dto.name)

                await os.rename(target, destination)
        except FileNotFoundError as error:
            raise NotFoundError('Path "{path}" not found', path=dto.path) from error
        except (IsADirectoryError, NotADirectoryError) as error:
            raise ConflictError('Name "{name}" is already in use', name=dto.name) from error

    async def duplicate(
        self,
        server_id: int,
        dto: FilesDuplicateDto
    ) -> None:
        """
        Duplicates one or multiple files/directories. Symbolic links are copied as links, never followed, so a copy
        cannot bring in content from outside the server root.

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
        sources = await self._collect_paths(
            server_id=server_id,
            relative_paths=dto.paths
        )

        for source in sources:
            copy_path = source.parent / f"{source.stem}_copy{source.suffix}"
            counter = 1

            while await os.path.islink(copy_path) or await os.path.exists(copy_path):
                copy_path = source.parent / f"{source.stem}_copy_{counter}{source.suffix}"
                counter += 1

            try:
                if await os.path.isdir(source) and not await os.path.islink(source):
                    await copytree(str(source), str(copy_path), symlinks=True)
                else:
                    await copy2(str(source), str(copy_path), follow_symlinks=False)
            except FileNotFoundError as error:
                raise NotFoundError('Path "{path}" not found', path=source.name) from error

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
        target = self._resolve_path(server_id, dto.path)

        if not await os.path.exists(target):
            raise NotFoundError('File "{path}" not found', path=dto.path)

        if not await os.path.isfile(target):
            raise NotFoundError('Path "{path}" is not a file', path=dto.path)

        destination = (
            self._resolve_path(server_id, dto.destination_path)
            if dto.destination_path
            else target.parent
        )

        if dto.destination_path and not await os.path.isdir(destination):
            raise NotFoundError('Destination path "{path}" is not a directory', path=dto.destination_path)

        try:
            await self.archives_manager.extract_zip(
                source=target,
                destination=destination
            )
        except FileNotFoundError as error:
            raise NotFoundError('File "{path}" not found', path=dto.path) from error

    async def delete(
        self,
        server_id: int,
        dto: FilesDeleteDto
    ) -> None:
        """
        Deletes one or multiple files/directories. A symbolic link is removed itself, its target is kept.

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
        targets = await self._collect_paths(
            server_id=server_id,
            relative_paths=dto.paths
        )

        for target in targets:
            try:
                if await os.path.isdir(target) and not await os.path.islink(target):
                    await rmtree(str(target))
                else:
                    await os.remove(target)
            except FileNotFoundError:
                pass