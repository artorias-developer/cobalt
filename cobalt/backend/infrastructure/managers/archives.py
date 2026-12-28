#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from contextlib import aclosing
from datetime import datetime, timezone
from pathlib import Path
from stat import S_IFDIR, S_IFREG
from typing import AsyncGenerator, AsyncIterable, ClassVar, List
from zlib import MAX_WBITS, compressobj

from aiofiles import os, open
from stream_unzip import UnzipError, async_stream_unzip
from stream_zip import ZIP_64, AsyncMemberFile, async_stream_zip

from domain.exceptions import (
    ConflictError,
    PermissionsError
)
from application.contracts.managers import AbstractArchivesManager


class ArchivesManager(AbstractArchivesManager):
    """
    ZIP archives that are written and read in chunks, so their size does not matter for the memory.
    """
    _STREAMING_CHUNK_SIZE: ClassVar[int] = 128 * 1024
    _COMPRESSION_LEVEL: ClassVar[int] = 0
    _EXTRACT_MAX_ENTRIES: ClassVar[int] = 100_000
    _EXTRACT_MAX_TOTAL_SIZE: ClassVar[int] = 10 * 1024 * 1024 * 1024
    _EXTRACT_FREE_SPACE_RESERVE: ClassVar[int] = 1024 * 1024 * 1024
    # The dates a ZIP entry can hold: the DOS date starts in 1980, the Unix timestamp has 32 bits.
    _MODIFIED_AT_MINIMUM: ClassVar[datetime] = datetime(1980, 1, 1, tzinfo=timezone.utc)
    _MODIFIED_AT_MAXIMUM: ClassVar[datetime] = datetime(2038, 1, 19, tzinfo=timezone.utc)
    _BYTES_IN_MEGABYTE: ClassVar[int] = 1024 * 1024

    @staticmethod
    async def _read_file_chunks(
        path: Path,
        chunk_size: int
    ) -> AsyncGenerator[bytes, None]:
        """
        Reads a file in chunks asynchronously.

        Parameters:
        - path: Absolute path to the file.
        - chunk_size: File read chunk size in bytes.

        Yields:
        - bytes: File content chunk.
        """
        async with open(path, mode="rb") as file:
            while True:
                chunk = await file.read(chunk_size)

                if not chunk:
                    break

                yield chunk

    @staticmethod
    def _decode_name(
        raw_name: bytes
    ) -> str:
        """
        Decodes a ZIP entry name. Falls back to CP437 (the ZIP default) for non-UTF-8 names.

        Parameters:
        - raw_name: Raw entry name.

        Returns:
        - str: Decoded entry name.
        """
        try:
            return raw_name.decode("utf-8")
        except UnicodeDecodeError:
            # Encoding of old archives without the UTF-8 flag. Every byte is valid in it.
            return raw_name.decode("cp437")

    @staticmethod
    async def _get_empty_content() -> AsyncGenerator[bytes, None]:
        """
        Gives the content of a directory entry: nothing.

        Parameters:
        - None.

        Yields:
        - bytes: Never.
        """
        for chunk in ():
            yield chunk

    def _get_modified_at(
        self,
        timestamp: float
    ) -> datetime:
        """
        Converts the modification time of a file to the closest date a ZIP entry can hold.

        Parameters:
        - timestamp: Modification time in seconds.

        Returns:
        - datetime: Date between 1980 and 2038.
        """
        timestamp = max(timestamp, self._MODIFIED_AT_MINIMUM.timestamp())
        timestamp = min(timestamp, self._MODIFIED_AT_MAXIMUM.timestamp())

        return datetime.fromtimestamp(timestamp, tz=timezone.utc)

    async def _walk_dir(
        self,
        base: Path,
        current: Path
    ) -> AsyncGenerator[AsyncMemberFile, None]:
        """
        Recursively walks a directory and yields async_stream_zip member tuples. Symlinks and special files (sockets,
        FIFOs, devices) are skipped, so the archive can never include anything from outside the walked directory and
        cannot loop. Entries that disappear during the walk are skipped. An empty directory gets an entry of its own.

        Parameters:
        - base: Absolute path to the root directory being archived (used for arc name).
        - current: Absolute path to the directory currently being walked.

        Yields:
        - AsyncMemberFile: Member tuple for async_stream_zip.
        """
        try:
            entries = list(await os.scandir(current))
            current_stat = await os.stat(current)
        except (FileNotFoundError, NotADirectoryError):
            return

        if not entries:
            yield (
                f"{Path(base.name) / current.relative_to(base)}/",
                self._get_modified_at(current_stat.st_mtime),
                S_IFDIR | 0o700,
                ZIP_64,
                self._get_empty_content()
            )

            return

        directories = []
        files = []

        for entry in entries:
            entry_path = Path(entry.path)

            try:
                # A link can point outside the server root.
                if entry.is_symlink():
                    continue

                if entry.is_dir(follow_symlinks=False):
                    directories.append(entry_path)
                elif entry.is_file(follow_symlinks=False):
                    files.append(entry_path)
            except OSError:
                continue

        for file_path in sorted(files, key=lambda p: p.name):
            try:
                stat = await os.stat(file_path)
            except FileNotFoundError:
                continue

            modified_at = self._get_modified_at(stat.st_mtime)
            arc_name = str(Path(base.name) / file_path.relative_to(base))

            yield (
                arc_name,
                modified_at,
                S_IFREG | 0o600,
                ZIP_64,
                self._read_file_chunks(file_path, self._STREAMING_CHUNK_SIZE)
            )

        for directory in sorted(directories, key=lambda p: p.name):
            async for member in self._walk_dir(base, directory):
                yield member

    async def _collect_members(
        self,
        paths: List[Path]
    ) -> AsyncGenerator[AsyncMemberFile, None]:
        """
        Yields async_stream_zip member tuples for all given paths recursively.

        Parameters:
        - paths: List of resolved absolute paths.

        Yields:
        - AsyncMemberFile: Member tuple for async_stream_zip.
        """
        for target in paths:
            if await os.path.isdir(target):
                async for member in self._walk_dir(target, target):
                    yield member
            else:
                try:
                    stat = await os.stat(target)
                except FileNotFoundError:
                    continue

                modified_at = self._get_modified_at(stat.st_mtime)

                yield (
                    target.name,
                    modified_at,
                    S_IFREG | 0o600,
                    ZIP_64,
                    self._read_file_chunks(target, self._STREAMING_CHUNK_SIZE)
                )

    async def stream_zip(
        self,
        paths: List[Path]
    ) -> AsyncIterable[bytes]:
        """
        Creates a ZIP archive from the given paths and streams it as byte chunks.

        The files are stored as deflate streams of level zero: they are not compressed, so the archive costs almost no
        CPU time. The stored methods of stream_zip (`NO_COMPRESSION_*`) are not used, because they read every file into
        the memory first to write its size and checksum before its content.

        Parameters:
        - paths: List of resolved absolute paths to archive.

        Returns:
        - AsyncIterable: ZIP archive byte chunks.
        """
        return async_stream_zip(
            files=self._collect_members(paths),
            get_compressobj=lambda: compressobj(
                level=self._COMPRESSION_LEVEL,
                wbits=-MAX_WBITS
            )
        )

    async def _get_extract_size_limit(
        self,
        destination: Path
    ) -> int:
        """
        Returns how many bytes an extraction into the destination may write: the size limit, but no more than the free
        disk space minus the reserve.

        Parameters:
        - destination: Destination directory.

        Returns:
        - int: Size limit in bytes (never negative).
        """
        file_system = await os.statvfs(destination)
        free_space = file_system.f_bavail * file_system.f_frsize

        return max(0, min(self._EXTRACT_MAX_TOTAL_SIZE, free_space - self._EXTRACT_FREE_SPACE_RESERVE))

    async def extract_zip(
        self,
        source: Path,
        destination: Path
    ) -> None:
        """
        Extracts a ZIP archive to the destination path. Every entry is validated to stay inside the destination
        directory (zip-slip protection), including entries that pass through already existing symlinks. Zip bombs are
        stopped while streaming: the number of entries is capped and the total size of the extracted data may not exceed
        the size limit or the free disk space minus a reserve; the file being written when a limit is hit is removed.

        Parameters:
        - source: Absolute path to the ZIP archive.
        - destination: Absolute path to the destination directory.

        Returns:
        - None.

        Raises:
        - PermissionsError: If an entry points outside the destination directory.
        - ConflictError: If the archive is invalid, an entry conflicts with an existing path or the archive exceeds the
          extraction limits.
        """
        root = destination.resolve()
        size_limit = await self._get_extract_size_limit(root)
        entries_count = 0
        extracted_size = 0

        source_chunks = self._read_file_chunks(source, self._STREAMING_CHUNK_SIZE)
        members = async_stream_unzip(source_chunks)

        try:
            async with aclosing(source_chunks), aclosing(members):
                async for raw_name, _, unzipped_chunks in members:
                    entries_count += 1

                    if entries_count > self._EXTRACT_MAX_ENTRIES:
                        raise ConflictError(
                            "Archive has more than {limit} entries",
                            limit=self._EXTRACT_MAX_ENTRIES
                        )

                    decoded = self._decode_name(raw_name)
                    is_directory = decoded.endswith("/")
                    file_path = (root / decoded).resolve()

                    if not file_path.is_relative_to(root):
                        raise PermissionsError('Archive entry "{name}" points outside the destination', name=decoded)

                    if file_path == root:
                        if not is_directory:
                            raise PermissionsError('Archive entry "{name}" is not a valid file name', name=decoded)

                        # The content of every entry has to be read before the next one.
                        async for _ in unzipped_chunks:
                            pass
                        continue

                    try:
                        if is_directory:
                            await os.makedirs(file_path, exist_ok=True)

                            async for _ in unzipped_chunks:
                                pass
                            continue

                        await os.makedirs(file_path.parent, exist_ok=True)

                        async with open(file_path, mode="wb") as file:
                            async for chunk in unzipped_chunks:
                                extracted_size += len(chunk)

                                if extracted_size > size_limit:
                                    await file.close()
                                    await os.remove(file_path)

                                    raise ConflictError(
                                        "Extracted archive exceeds {limit} MB",
                                        limit=size_limit // self._BYTES_IN_MEGABYTE
                                    )

                                await file.write(chunk)
                    except (FileExistsError, NotADirectoryError, IsADirectoryError) as error:
                        raise ConflictError('Path "{path}" already exists', path=decoded.rstrip("/")) from error
        except UnzipError as error:
            raise ConflictError('File "{name}" is not a valid ZIP archive', name=source.name) from error
