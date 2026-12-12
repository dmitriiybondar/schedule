"""limit user field lengths

Revision ID: 457c3ab63a98
Revises: ed05c360cbb4
Create Date: 2026-12-12 23:23:23.702697

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '457c3ab63a98'
down_revision: Union[str, Sequence[str], None] = 'ed05c360cbb4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_COLUMNS = [
    ("username", 32, True),
    ("phone_number", 20, False),
    ("full_name", 100, False),
    ("avatar", 255, True),
]

def upgrade() -> None:
    """Upgrade schema."""
    for name, length, nullable in _COLUMNS:
        op.alter_column(
            "users", name,
            type_=sa.String(length),
            existing_nullable=nullable,
        )


def downgrade() -> None:
    """Downgrade schema."""
    for name, length, nullable in _COLUMNS:
        op.alter_column(
            "users", name,
            type_=sa.String(),
            existing_type=sa.String(length),
            existing_nullable=nullable
        )
