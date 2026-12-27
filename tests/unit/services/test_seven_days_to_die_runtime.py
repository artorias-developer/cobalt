#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Runtime script of 7 Days to Die while the game is still starting (Telnet is not available yet).
The game and "nc" are replaced with small scripts.
"""

from contextlib import suppress
from os import environ, killpg
from pathlib import Path
from signal import SIGKILL, SIGTERM
from subprocess import Popen
from time import monotonic, sleep

import pytest

from application.contracts import games as contracts_games


RUNTIME_SCRIPT = (
    Path(contracts_games.__file__).parents[3] / "games/seven_days_to_die/vanilla/build/scripts/runtime.sh"
)
TIMEOUT_SECONDS = 15


@pytest.fixture
def start_runtime(tmp_path):
    processes = []

    def _write_command(path: Path, body: str) -> None:
        path.write_text(f"#!/bin/bash\n{body}\n")
        path.chmod(0o755)

    def _start_runtime(server_body: str) -> Popen:
        commands_dir = tmp_path / "commands"
        commands_dir.mkdir()
        _write_command(commands_dir / "nc", "exit 1")
        _write_command(tmp_path / "7DaysToDieServer.x86_64", server_body)

        process = Popen(
            ["bash", str(RUNTIME_SCRIPT)],
            env={
                "PATH": f"{commands_dir}:{environ['PATH']}",
                "SERVER_ROOT": str(tmp_path),
                "SERVER_FIFO": str(tmp_path / "fifo")
            },
            start_new_session=True
        )
        processes.append(process)

        return process

    yield _start_runtime

    for process in processes:
        # The whole group: a failed test must not leave the fake server running.
        with suppress(ProcessLookupError):
            killpg(process.pid, SIGKILL)

        process.wait()


def test_server_crash_during_start_ends_script(start_runtime):
    process = start_runtime("exit 3")

    assert process.wait(timeout=TIMEOUT_SECONDS) == 3


def test_stop_during_start_stops_server_gracefully(start_runtime, tmp_path):
    process = start_runtime(
        f"trap 'touch {tmp_path}/saved; exit 0' TERM; touch {tmp_path}/started; while true; do sleep 0.1; done"
    )

    deadline = monotonic() + TIMEOUT_SECONDS

    while not (tmp_path / "started").exists():
        assert monotonic() < deadline, "The server was not started"
        sleep(0.05)

    process.send_signal(SIGTERM)
    process.wait(timeout=TIMEOUT_SECONDS)

    assert (tmp_path / "saved").exists()
