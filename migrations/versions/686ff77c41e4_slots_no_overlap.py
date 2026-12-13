"""slots_no_overlap

Revision ID: 686ff77c41e4
Revises: 1f4340fb22cc
Create Date: 2026-12-13 22:02:44.400243

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '686ff77c41e4'
down_revision: Union[str, Sequence[str], None] = '1f4340fb22cc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute("""
        ALTER TABLE slots ADD CONSTRAINT slots_no_overlap
        EXCLUDE USING gist (
            host_id WITH =,
            tsrange(date + start_time, date + end_time) WITH &&
        )
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE slots DROP CONSTRAINT slots_no_overlap")
