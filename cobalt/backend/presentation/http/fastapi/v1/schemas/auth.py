#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class AuthLoginSchema(BaseModel):
    """
    Request body of a sign-in.
    """
    login: str = Field(
        ...,
        title="Login",
        description="User login"
    )

    password: str = Field(
        ...,
        title="Password",
        description="User password"
    )

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "example": {
                "login": "john_doe",
                "password": "SecurePass123"
            }
        }
    )

class AuthChangeCredentialsSchema(BaseModel):
    """
    Request body with a new login or password. A new password needs the current one in `old_password`.
    """
    login: Optional[str] = Field(
        None,
        title="Login",
        description="New login"
    )

    old_password: Optional[str] = Field(
        None,
        title="Old password",
        description="Current password"
    )

    new_password: Optional[str] = Field(
        None,
        title="New password",
        description="New password"
    )

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "example": {
                "login": "new_login",
                "old_password": "OldPass123",
                "new_password": "NewPass123"
            }
        }
    )
