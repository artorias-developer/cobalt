#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod


class AbstractHasher(ABC):
    """
    Hasher of the passwords. Implemented by :class:`BcryptHasher`.
    """

    @abstractmethod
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
        ...

    @abstractmethod
    async def hash(
        self,
        plain: str,
        salt: str
    ) -> str:
        """
        Hashes a plain text. CPU-heavy: implementations must not block the event loop.

        Parameters:
        - plain: Password as it was typed.
        - salt: Salt of the user.

        Returns:
        - str: Hashed text.
        """
        ...

    @abstractmethod
    async def verify(
        self,
        plain: str,
        hashed: str,
        salt: str
    ) -> bool:
        """
        Verifies a plain text against the hash. CPU-heavy: implementations must not block the event loop.

        Parameters:
        - plain: Password as it was typed.
        - hashed: Stored hash.
        - salt: Salt of the user.

        Returns:
        - bool: True if plain text matches hash.
        """
        ...
