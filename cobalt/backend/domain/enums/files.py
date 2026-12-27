#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class FileTypeEnum(StrEnum):
    """
    Kinds of entries in the file manager.
    """
    FILE = "file"
    DIRECTORY = "directory"