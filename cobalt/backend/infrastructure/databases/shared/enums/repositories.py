#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class RepositoryOperationsEnum(StrEnum):
    """
    Operations of a repository. The same integrity error means different things for them.
    """
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
