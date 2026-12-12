"""limit comment length

Revision ID: e8a213c34609
Revises: 50e6fcf75613
Create Date: 2026-12-12 22:33:34.681853

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e8a213c34609'
down_revision: Union[str, Sequence[str], None] = '50e6fcf75613'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "slots", "comment",
        type_=sa.String(500),
        existing_type=sa.String(),
        existing_nullable=True,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "slots", "comment",
        type_=sa.String(),
        existing_type=sa.String(500),
        existing_nullable=True,
    )
