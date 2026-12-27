#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from re import compile as re_compile
from typing import ClassVar, Pattern

from domain.value_objects import AbstractValueObject


@dataclass(frozen=True, slots=True)
class LoaderName(AbstractValueObject):
    """
    Name of a loader.
    """
    value: str

    _PATTERN: ClassVar[Pattern] = re_compile(r"^[a-z_]+$")
    _MIN_LENGTH: ClassVar[int] = 1
    _MAX_LENGTH: ClassVar[int] = 32

    def _validate(self) -> None:
        """
        Validates the loader name.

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
class LoaderVersion(AbstractValueObject):
    """
    Version of a loader.
    """
    value: str

    _MIN_LENGTH: ClassVar[int] = 1
    _MAX_LENGTH: ClassVar[int] = 16

    def _validate(self) -> None:
        """
        Validates the loader version.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If the value is too short, or if the value is too long.
        """
        self._validate_length(
            value=self.value,
            min_length=self._MIN_LENGTH,
            max_length=self._MAX_LENGTH
        )