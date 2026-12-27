#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

"""Add servers deletion states

Revision ID: e8a3c6d9b2f5
Revises: d7e2b5c8a1f4
Create Date: 2026-12-27 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'e8a3c6d9b2f5'
down_revision: Union[str, Sequence[str], None] = 'd7e2b5c8a1f4'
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
    op.execute("ALTER TYPE serverstateenum ADD VALUE IF NOT EXISTS 'DELETING'")
    op.execute("ALTER TYPE serverstateenum ADD VALUE IF NOT EXISTS 'DELETE_FAILED'")


def downgrade() -> None:
    """
    Reverts this migration.

    Parameters:
    - None.

    Returns:
    - None.
    """
    # Postgres cannot remove enum values; the servers stay deletable in a state the previous version knows.
    op.execute("UPDATE servers SET state = 'INSTALL_FAILED' WHERE state IN ('DELETING', 'DELETE_FAILED')")
