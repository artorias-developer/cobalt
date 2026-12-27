#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from re import compile as re_compile
from typing import ClassVar, Pattern

from domain.value_objects import AbstractValueObject


@dataclass(frozen=True, slots=True)
class Login(AbstractValueObject):
    """
    Login of a user.
    """
    value: str

    _PATTERN: ClassVar[Pattern] = re_compile(r"^[a-zA-Zа-яА-ЯёЁіІїЇєЄ0-9_\-' ]+$")
    _MIN_LENGTH: ClassVar[int] = 1
    _MAX_LENGTH: ClassVar[int] = 32

    def _validate(self) -> None:
        """
        Validates the user login.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If the value is too short, if the value is too long, or if the value has characters that are
          not allowed.
        """
        self._validate_length(
            value=self.value,
            min_length=self._MIN_LENGTH,
            max_length=self._MAX_LENGTH
        )

        self._validate_pattern(
            value=self.value,
            pattern=self._PATTERN
        )

@dataclass(frozen=True, slots=True)
class Password(AbstractValueObject):
    """
    Password as it was typed.
    """
    value: str

    _PATTERN: ClassVar[Pattern] = re_compile(r"^\S(?:[^\x00-\x1f\x7f]*\S)?$")
    _MIN_LENGTH: ClassVar[int] = 3
    _MAX_LENGTH: ClassVar[int] = 64

    def _validate(self) -> None:
        """
        Validates the password.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If the value is too short, if the value is too long, or if the value has characters that are
          not allowed.
        """
        self._validate_length(
            value=self.value,
            min_length=self._MIN_LENGTH,
            max_length=self._MAX_LENGTH
        )

        self._validate_pattern(
            value=self.value,
            pattern=self._PATTERN
        )

@dataclass(frozen=True, slots=True)
class HashedPassword(AbstractValueObject):
    """
    Hash of a password.
    """
    value: str

    _MAX_LENGTH: ClassVar[int] = 128

    def _validate(self) -> None:
        """
        Validates the hashed password.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If the value is too short, or if the value is too long.
        """
        self._validate_length(
            value=self.value,
            max_length=self._MAX_LENGTH
        )

@dataclass(frozen=True, slots=True)
class Salt(AbstractValueObject):
    """
    Salt of a password hash.
    """
    value: str

    _MAX_LENGTH: ClassVar[int] = 128

    def _validate(self) -> None:
        """
        Validates the salt.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If the value is too short, or if the value is too long.
        """
        self._validate_length(
            value=self.value,
            max_length=self._MAX_LENGTH
        )
