"""server defaults role and state

Revision ID: 15be0661b0c0
Revises: 457c3ab63a98
Create Date: 2026-12-13 00:58:02.407179

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '15be0661b0c0'
down_revision: Union[str, Sequence[str], None] = '457c3ab63a98'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column("users", "role", server_default="user")
    op.alter_column("slots", "state", server_default="active")


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column("users", "role", server_default=None)
    op.alter_column("slots", "state", server_default=None)
