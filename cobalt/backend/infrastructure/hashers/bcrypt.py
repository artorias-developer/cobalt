#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from asyncio import to_thread
from os import urandom
from hashlib import sha256

from bcrypt import hashpw, gensalt, checkpw

from application.contracts.hashers import AbstractHasher
from application.contracts.loggers import AbstractLogger


class BcryptHasher(AbstractHasher):
    """
    Hasher built on bcrypt with a salt of the user and a pepper of the installation.
    """
    logger: AbstractLogger
    pepper: str
    bcrypt_rounds: int

    def __init__(
        self,
        logger: AbstractLogger,
        pepper: str,
        bcrypt_rounds: int = 12
    ):
        self.logger = logger
        self.pepper = pepper
        self.bcrypt_rounds = bcrypt_rounds

    def _prepare_password(
        self,
        password: str,
        salt: str
    ) -> bytes:
        """
        Prepares a password for hashing or verification.

        Parameters:
        - password: Password to prepare.
        - salt: Salt of the user.

        Returns:
        - bytes: SHA256 hash of the password with pepper and salt.
        """
        peppered_password = f"{password}{self.pepper}".encode("utf-8")
        peppered_hash = sha256(peppered_password).hexdigest()

        salted_hash = f"{salt}{peppered_hash}".encode("utf-8")
        # bcrypt uses no more than 72 bytes, the digest is always shorter.
        return sha256(salted_hash).hexdigest().encode("utf-8")

    def generate_salt(
        self,
        length: int = 32
    ) -> str:
        """
        Generates a random salt.

        Parameters:
        - length: Length in bytes.

        Returns:
        - str: Hex salt.
        """
        return urandom(length).hex()

    async def hash(
        self,
        plain: str,
        salt: str
    ) -> str:
        """
        Hashes a plain text using salt + pepper + SHA256 + bcrypt.

        Parameters:
        - plain: Password as it was typed.
        - salt: Salt of the user.

        Returns:
        - str: Hashed text.
        """
        sha256_hash = self._prepare_password(
            password=plain,
            salt=salt
        )

        # bcrypt is slow on purpose and would block the event loop.
        bcrypt_hash = await to_thread(
            hashpw,
            sha256_hash,
            gensalt(self.bcrypt_rounds)
        )

        return bcrypt_hash.decode("utf-8")

    async def verify(
        self,
        plain: str,
        hashed: str,
        salt: str
    ) -> bool:
        """
        Checks a password against its hash.

        Parameters:
        - plain: Password as it was typed.
        - hashed: Stored hash.
        - salt: Salt of the user.

        Returns:
        - bool: True if plain text matches hash.
        """
        sha256_hash = self._prepare_password(
            password=plain,
            salt=salt
        )

        # bcrypt is slow on purpose and would block the event loop.
        return await to_thread(
            checkpw,
            sha256_hash,
            hashed.encode("utf-8")
        )
