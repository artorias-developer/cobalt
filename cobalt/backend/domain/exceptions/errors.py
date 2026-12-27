#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from domain.exceptions import BaseError


class UnexpectedError(BaseError):
    """
    Failure the user cannot do anything about, such as an external system that does not answer. The API answers with
    500.
    """
    ...

class ValidationError(BaseError):
    """
    Input that does not pass the checks of the domain, for example of a value object. The API answers with 400.
    """
    ...

class AuthenticationError(BaseError):
    """
    Request without a valid session, or a wrong login or password. The API answers with 401.
    """
    ...

class PermissionsError(BaseError):
    """
    Action the user may not perform. The API answers with 403.
    """
    ...

class NotFoundError(BaseError):
    """
    Requested object that does not exist. The API answers with 404.
    """
    ...

class ConflictError(BaseError):
    """
    Action that does not fit the current state, for example a taken name or a server that is being installed. The API
    answers with 409.
    """
    ...
