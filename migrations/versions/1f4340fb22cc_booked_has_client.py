"""booked has client

Revision ID: 1f4340fb22cc
Revises: 15be0661b0c0
Create Date: 2026-12-13 01:10:50.134001

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1f4340fb22cc'
down_revision: Union[str, Sequence[str], None] = '15be0661b0c0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_check_constraint(
        op.f("ck_slots_booked_has_client"),
        "slots",
        "(state = 'booked') = (client_id IS NOT NULL)",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(op.f("ck_slots_booked_has_client"), "slots", type_="check")
