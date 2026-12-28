#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from io import BytesIO
from os import urandom, utime
from pathlib import Path
from typing import Dict, List
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from domain.exceptions import ConflictError, PermissionsError
from infrastructure.managers import ArchivesManager


def make_zip(path: Path, files: Dict[str, bytes]) -> Path:
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)

    return path


async def read_streamed_zip(manager: ArchivesManager, paths: List[Path]) -> Dict[str, bytes]:
    stream = await manager.stream_zip(paths=paths)

    with ZipFile(BytesIO(b"".join([chunk async for chunk in stream]))) as archive:
        assert archive.testzip() is None
        return {name: archive.read(name) for name in archive.namelist()}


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


class TestStreamZip:
    async def test_packs_files_and_directories_with_their_content(self, manager, tmp_path):
        world = tmp_path / "world"
        (world / "region").mkdir(parents=True)
        (world / "level.dat").write_bytes(b"level")
        (world / "region" / "r.0.0.mca").write_bytes(b"\x00" * 300_000)
        (tmp_path / "server.properties").write_text("motd=Привет", encoding="utf-8")

        content = await read_streamed_zip(manager, [world, tmp_path / "server.properties"])

        assert content == {
            "world/level.dat": b"level",
            "world/region/r.0.0.mca": b"\x00" * 300_000,
            "server.properties": "motd=Привет".encode("utf-8")
        }

    async def test_links_inside_a_directory_are_skipped(self, manager, tmp_path):
        (tmp_path / "secret.txt").write_text("secret")
        world = tmp_path / "world"
        world.mkdir()
        (world / "level.dat").write_bytes(b"level")
        (world / "link.txt").symlink_to(tmp_path / "secret.txt")

        assert await read_streamed_zip(manager, [world]) == {"world/level.dat": b"level"}

    async def test_deleted_file_is_skipped(self, manager, tmp_path):
        (tmp_path / "kept.txt").write_bytes(b"kept")

        content = await read_streamed_zip(manager, [tmp_path / "deleted.txt", tmp_path / "kept.txt"])

        assert content == {"kept.txt": b"kept"}

    async def test_result_can_be_extracted(self, manager, tmp_path, destination):
        (tmp_path / "Мир.txt").write_bytes(b"world")
        stream = await manager.stream_zip(paths=[tmp_path / "Мир.txt"])
        source = tmp_path / "archive.zip"
        source.write_bytes(b"".join([chunk async for chunk in stream]))

        await manager.extract_zip(source=source, destination=destination)

        assert (destination / "Мир.txt").read_bytes() == b"world"

    @pytest.mark.parametrize("modified_at", [0, 5_000_000_000], ids=["before 1980", "after 2038"])
    async def test_date_out_of_the_zip_range_does_not_break_the_archive(self, manager, tmp_path, modified_at):
        path = tmp_path / "old.txt"
        path.write_bytes(b"old")
        utime(path, (modified_at, modified_at))

        assert await read_streamed_zip(manager, [path]) == {"old.txt": b"old"}

    async def test_empty_directories_are_kept(self, manager, tmp_path, destination):
        (tmp_path / "world" / "datapacks").mkdir(parents=True)
        (tmp_path / "mods").mkdir()

        stream = await manager.stream_zip(paths=[tmp_path / "world", tmp_path / "mods"])
        source = tmp_path / "archive.zip"
        source.write_bytes(b"".join([chunk async for chunk in stream]))
        await manager.extract_zip(source=source, destination=destination)

        assert (destination / "world" / "datapacks").is_dir()
        assert (destination / "mods").is_dir()

    async def test_big_file_is_streamed_and_not_collected_in_memory(self, manager, tmp_path):
        path = tmp_path / "world.bin"
        path.write_bytes(urandom(4 * 1024 * 1024))
        read_size = 0
        read_chunks = manager._read_file_chunks

        async def counting_read(path, chunk_size):
            nonlocal read_size

            async for chunk in read_chunks(path, chunk_size):
                read_size += len(chunk)
                yield chunk

        manager._read_file_chunks = counting_read
        stream = await manager.stream_zip(paths=[path])
        written_size = 0
        largest_gap = 0

        async for chunk in stream:
            written_size += len(chunk)
            largest_gap = max(largest_gap, read_size - written_size)

        assert written_size > 4 * 1024 * 1024
        assert largest_gap < 1024 * 1024
