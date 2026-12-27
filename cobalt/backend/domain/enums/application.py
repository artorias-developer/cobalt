#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class EnvironmentEnum(StrEnum):
    """
    Environment the application runs in.
    """
    DEVELOPMENT = "dev"
    PRODUCTION = "prod"