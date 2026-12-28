#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass(slots=True)
class ContainerLog:
    """
    One line of a container log. The timestamp is the position in the stream: after an interruption the logs are read
    again from it.
    """
    message: str
    timestamp_nanoseconds: Optional[int] = None


@dataclass(slots=True)
class ContainerReference:
    """
    A container of a list: its ID and its names.
    """
    container_id: str
    names: List[str]


@dataclass(slots=True)
class ContainerParameters:
    """
    Everything needed to build the image of a container and to create the container.
    """
    container_file: str
    build_args: Dict[str, Any]
    image_labels: Dict[str, str]
    image_kwargs: Dict[str, Any]
    volumes: Dict[str, Dict[str, str]]
    environment: Dict[str, str]
    container_labels: Dict[str, str]
    container_kwargs: Dict[str, Any]


@dataclass(slots=True)
class ContainerStatus:
    """
    State of a container: whether it runs and the port it publishes on the host, None without one.
    """
    running: bool
    port: Optional[int]
