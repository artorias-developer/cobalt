#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

class RoomsConstants:
    """
    Names of the WebSocket rooms.
    """
    HOST_CPU_METRICS_KEY: str = "metrics:host:cpu"
    HOST_RAM_METRICS_KEY: str = "metrics:host:ram"
    SERVER_CPU_METRICS_KEY: str = "metrics:server:cpu:{server_id}"
    SERVER_RAM_METRICS_KEY: str = "metrics:server:ram:{server_id}"

    HOST_LOGS_KEY: str = "logs:host"
    SERVER_LOGS_KEY: str = "logs:server:{server_id}"

    SERVERS_STATES_KEY: str = "servers:states"


class ConnectionConstants:
    """
    Close codes of the WebSocket connections.
    """
    RECONNECT_CLOSE_CODE: int = 4000
    RECONNECT_CLOSE_REASON: str = "reconnect"
