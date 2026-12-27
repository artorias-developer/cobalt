#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod

from domain.enums import LanguageEnum


class AbstractI18nManager(ABC):
    """
    Translations of the messages for the user. Implemented by :class:`I18nManager`.
    """

    @abstractmethod
    def activate(
        self,
        language: LanguageEnum
    ) -> None:
        """
        Chooses the language of the current request. Other requests are not affected.

        Parameters:
        - language: Language to use.

        Returns:
        - None.
        """
        ...

    @abstractmethod
    def gettext(
        self,
        message: str
    ) -> str:
        """
        Translates a message to the language chosen with :meth:`activate`.

        Parameters:
        - message: Message to translate.

        Returns:
        - str: Translated message.
        """
        ...

    @abstractmethod
    def get_default_language(self) -> LanguageEnum:
        """
        Gets the language used for users who have not chosen one.

        Parameters:
        - None.

        Returns:
        - LanguageEnum: Default language.
        """
        ...