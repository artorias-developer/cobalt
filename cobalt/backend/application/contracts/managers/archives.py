#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
from abc import ABC, abstractmethod
from typing import AsyncIterable, Optional, Any, List


class AbstractArchivesManager(ABC):
    """
    Packing and extracting of archives. Implemented by :class:`ArchivesManager`.
    """

    @abstractmethod
    async def stream_zip(
        self,
        paths: List[Path],
        chunk_size: Optional[int] = None,
        compression: Optional[Any] = None
    ) -> AsyncIterable[bytes]:
        """
        Packs files and directories into an archive and yields it while it is being created.

        Parameters:
        - paths: List of resolved absolute paths to archive.
        - chunk_size: File read chunk size in bytes.
        - compression: Compression method.

        Returns:
        - AsyncIterable: Archive byte chunks.
        """
        ...

    @abstractmethod
    async def extract_zip(
        self,
        source: Path,
        destination: Path
    ) -> None:
        """
        Extracts an archive.

        Parameters:
        - source: Absolute path to the archive file.
        - destination: Absolute path to the destination directory.

        Returns:
        - None.

        Raises:
        - ConflictError: If the archive is damaged or is not a ZIP file, if the archive has too many entries, if the
          path already exists, or if the content is too large.
        - PermissionsError: If an entry of the archive points outside the destination, or if an entry of the archive has
          a name that is not allowed.
        """
        ...