#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Optional

from application.dtos.base import BaseDto


class AuthLoginDto(BaseDto):
    """
    Login and password of a sign-in, see :meth:`AbstractAuthService.login`.
    """
    login: str
    password: str

class AuthSessionDto(BaseDto):
    """
    Session created by a sign-in. The router puts its ID into the session cookie.
    """
    session_id: str

class AuthUpdateCredentialsDto(BaseDto):
    """
    New login or password of the signed-in user. A new password needs the current one in `old_password`.
    """
    login: Optional[str] = None
    old_password: Optional[str] = None
    new_password: Optional[str] = None
