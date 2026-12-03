#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
from typing import Dict
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from domain.exceptions import ConflictError, PermissionsError
from infrastructure.managers import ArchivesManager


def make_zip(path: Path, files: Dict[str, bytes]) -> Path:
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)

    return path


@pytest.fixture
def manager() -> ArchivesManager:
    return ArchivesManager()


@pytest.fixture
def destination(tmp_path) -> Path:
    destination = tmp_path / "server"
    destination.mkdir()
    return destination


class TestExtractZip:
    async def test_extracts_files_and_directories(self, manager, tmp_path, destination):
        source = make_zip(tmp_path / "mods.zip", {"mods/a.jar": b"A", "config/": b"", "readme.txt": b"hi"})

        await manager.extract_zip(source=source, destination=destination)

        assert (destination / "mods" / "a.jar").read_bytes() == b"A"
        assert (destination / "config").is_dir()
        assert (destination / "readme.txt").read_bytes() == b"hi"

    async def test_zip_slip_is_rejected(self, manager, tmp_path, destination):
        source = make_zip(tmp_path / "evil.zip", {"../evil.txt": b"x"})

        with pytest.raises(PermissionsError):
            await manager.extract_zip(source=source, destination=destination)

        assert not (tmp_path / "evil.txt").exists()

    async def test_too_many_entries_is_rejected(self, manager, tmp_path, destination, monkeypatch):
        monkeypatch.setattr(ArchivesManager, "_EXTRACT_MAX_ENTRIES", 2)
        source = make_zip(tmp_path / "many.zip", {f"file_{index}.txt": b"x" for index in range(3)})

        with pytest.raises(ConflictError) as error:
            await manager.extract_zip(source=source, destination=destination)

        assert error.value.kwargs == {"limit": 2}
        assert not (destination / "file_2.txt").exists()

    async def test_bomb_is_stopped_at_size_limit_and_partial_file_removed(
        self, manager, tmp_path, destination, monkeypatch
    ):
        monkeypatch.setattr(ArchivesManager, "_EXTRACT_MAX_TOTAL_SIZE", 2 * 1024 * 1024)
        # 64 MB of zeros compress to a few dozen kilobytes.
        source = make_zip(tmp_path / "bomb.zip", {"zeros.bin": bytes(64 * 1024 * 1024)})
        assert source.stat().st_size < 1024 * 1024

        with pytest.raises(ConflictError) as error:
            await manager.extract_zip(source=source, destination=destination)

        assert error.value.kwargs == {"limit": 2}
        assert not (destination / "zeros.bin").exists()

    async def test_size_limit_counts_all_files(self, manager, tmp_path, destination, monkeypatch):
        monkeypatch.setattr(ArchivesManager, "_EXTRACT_MAX_TOTAL_SIZE", 1024 * 1024)
        source = make_zip(tmp_path / "two.zip", {"a.bin": bytes(700 * 1024), "b.bin": bytes(700 * 1024)})

        with pytest.raises(ConflictError):
            await manager.extract_zip(source=source, destination=destination)

        assert (destination / "a.bin").exists()
        assert not (destination / "b.bin").exists()

    async def test_limit_is_reduced_to_free_disk_space(self, manager, destination, monkeypatch):
        monkeypatch.setattr(ArchivesManager, "_EXTRACT_FREE_SPACE_RESERVE", 0)

        async def statvfs(path):
            return type("Statvfs", (), {"f_bavail": 10, "f_frsize": 1024})()

        monkeypatch.setattr("infrastructure.managers.archives.os.statvfs", statvfs)

        assert await manager._get_extract_size_limit(destination) == 10 * 1024
