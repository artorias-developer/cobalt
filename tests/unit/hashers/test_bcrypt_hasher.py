#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""
Bcrypt hasher: hashing and verification run off the event loop.
"""

from threading import get_ident
from unittest.mock import create_autospec

import pytest

import infrastructure.hashers.bcrypt as bcrypt_module
from application.contracts.loggers import AbstractLogger
from infrastructure.hashers.bcrypt import BcryptHasher


@pytest.fixture
def hasher() -> BcryptHasher:
    return BcryptHasher(
        logger=create_autospec(AbstractLogger, instance=True),
        pepper="pepper",
        bcrypt_rounds=4
    )


class TestHashAndVerify:
    async def test_verifies_own_hash(self, hasher):
        salt = hasher.generate_salt()
        hashed = await hasher.hash(plain="Secret123", salt=salt)

        assert await hasher.verify(plain="Secret123", hashed=hashed, salt=salt)
        assert not await hasher.verify(plain="Wrong123", hashed=hashed, salt=salt)

    async def test_bcrypt_runs_in_worker_thread(self, hasher, monkeypatch):
        loop_thread = get_ident()
        threads = []

        def record(original):
            def wrapper(*arguments):
                threads.append(get_ident())
                return original(*arguments)
            return wrapper

        monkeypatch.setattr(bcrypt_module, "hashpw", record(bcrypt_module.hashpw))
        monkeypatch.setattr(bcrypt_module, "checkpw", record(bcrypt_module.checkpw))

        hashed = await hasher.hash(plain="Secret123", salt="salt")
        await hasher.verify(plain="Secret123", hashed=hashed, salt="salt")

        assert len(threads) == 2
        assert loop_thread not in threads
