#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class ServerSortFieldEnum(StrEnum):
    """
    Fields the servers can be sorted by.
    """
    ID = "id"
    NAME = "name"
    GAME_ID = "game_id"
    LOADER_ID = "loader_id"
    VERSION = "version"
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"

class ServerStateEnum(StrEnum):
    """
    Steps in the life of a server: installation, upgrade and deletion. Whether it runs is not a state, see
    :class:`ContainerStatus`.
    """
    PENDING = "pending"
    INSTALLATION = "installation"
    INSTALL_FAILED = "install_failed"
    INSTALL_CANCELED = "install_canceled"
    INSTALLED = "installed"
    UPGRADING = "upgrading"
    UPGRADE_FAILED = "upgrade_failed"
    UPGRADE_CANCELED = "upgrade_canceled"
    DELETING = "deleting"
    DELETE_FAILED = "delete_failed"
