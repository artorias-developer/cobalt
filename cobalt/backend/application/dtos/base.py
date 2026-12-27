#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from pydantic import BaseModel, ConfigDict
from typing import TypeVar, Type, Dict, Any


T = TypeVar('T', bound='BaseDto')

class BaseDto(BaseModel):
    """
    Base of all DTOs. A DTO carries the data between the services and the layers around them, so neither the routers nor
    the repositories depend on the entities or the schemas of the other side.
    """
    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore",
        validate_assignment=False,
        validate_default=False
    )

    @classmethod
    def from_dict(cls: Type[T], data: Dict[str, Any]) -> T:
        """
        Converts a Python dict to a Pydantic model.

        Parameters:
        - data: Fields of the object.

        Returns:
        - Instance of the Dto class.
        """
        return cls.model_validate(data)