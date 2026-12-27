#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from typing import ClassVar, TypeVar, List, Generic

from domain.value_objects import AbstractValueObject


T = TypeVar("T")

@dataclass(frozen=True, slots=True)
class Search(AbstractValueObject):
    """
    Search text of a list.
    """
    value: str

    _MIN_LENGTH: ClassVar[int] = 1
    _MAX_LENGTH: ClassVar[int] = 128

    def _validate(self) -> None:
        """
        Validates the search query.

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

@dataclass(frozen=True, slots=True)
class PageNumber(AbstractValueObject):
    """
    Number of a page, starts at 1.
    """
    value: int

    _MIN_VALUE: ClassVar[int] = 1
    _MAX_VALUE: ClassVar[int] = 1_000_000

    def _validate(self) -> None:
        """
        Validates the page number value.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If the value is too small, or if the value is too large.
        """
        self._validate_range(
            value=self.value,
            min_value=self._MIN_VALUE,
            max_value=self._MAX_VALUE
        )

@dataclass(frozen=True, slots=True)
class PageLimit(AbstractValueObject):
    """
    Number of rows on a page. It is limited, so nobody can request a whole table.
    """
    value: int

    _MIN_VALUE: ClassVar[int] = 1
    _MAX_VALUE: ClassVar[int] = 100

    def _validate(self) -> None:
        """
        Validates the page limit value.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If the value is too small, or if the value is too large.
        """
        self._validate_range(
            value=self.value,
            min_value=self._MIN_VALUE,
            max_value=self._MAX_VALUE
        )

@dataclass(frozen=True, slots=True)
class Batch(AbstractValueObject, Generic[T]):
    """
    Items of one operation. The size is limited, so a single request cannot lock too many rows.
    """
    value: List[T]

    _MIN_SIZE: ClassVar[int] = 1
    _MAX_SIZE: ClassVar[int] = 100

    def _validate(self) -> None:
        """
        Validates the batch size.

        Parameters:
        - None.

        Returns:
        - None.

        Raises:
        - ValidationError: If there are too few items, or if there are too many items.
        """
        self._validate_size(
            value=self.value,
            min_size=self._MIN_SIZE,
            max_size=self._MAX_SIZE
        )
