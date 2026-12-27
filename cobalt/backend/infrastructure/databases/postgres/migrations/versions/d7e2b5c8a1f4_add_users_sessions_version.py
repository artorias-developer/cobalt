#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""Add users sessions version

Revision ID: d7e2b5c8a1f4
Revises: c4f1a7d2e9b3
Create Date: 2026-12-03 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd7e2b5c8a1f4'
down_revision: Union[str, Sequence[str], None] = 'c4f1a7d2e9b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Applies this migration.

    Parameters:
    - None.

    Returns:
    - None.
    """
    # Every existing user gets its own random version; new users get one from the application.
    op.add_column(
        'users',
        sa.Column(
            'sessions_version',
            sa.String(length=32),
            nullable=False,
            server_default=sa.text("substr(md5(random()::text), 1, 22)")
        )
    )
    op.alter_column('users', 'sessions_version', server_default=None)


def downgrade() -> None:
    """
    Reverts this migration.

    Parameters:
    - None.

    Returns:
    - None.
    """
    op.drop_column('users', 'sessions_version')
