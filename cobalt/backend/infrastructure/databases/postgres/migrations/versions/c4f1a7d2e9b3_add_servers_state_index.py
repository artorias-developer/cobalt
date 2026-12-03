"""Add servers state index

Revision ID: c4f1a7d2e9b3
Revises: b3c175a54344
Create Date: 2026-12-03 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'c4f1a7d2e9b3'
down_revision: Union[str, Sequence[str], None] = 'b3c175a54344'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index(op.f('ix_servers_state'), 'servers', ['state'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_servers_state'), table_name='servers')
