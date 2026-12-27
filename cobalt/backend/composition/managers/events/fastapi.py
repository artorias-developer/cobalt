#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from application.contracts.managers import (
    AbstractConnectionsManager,
    AbstractEventsManager
)
from presentation.ws.fastapi.v1.managers import EventsManager


def create_fastapi_events_manager(
    connections_manager: AbstractConnectionsManager
) -> AbstractEventsManager:
    """
    Creates the event manager. It is called once while the application is built, see :class:`ApplicationContainer`.

    Parameters:
    - connections_manager: :class:`AbstractConnectionsManager`.

    Returns:
    - AbstractEventsManager: :class:`EventsManager` that is ready to use.
    """
    return EventsManager(
        connections_manager=connections_manager
    )
