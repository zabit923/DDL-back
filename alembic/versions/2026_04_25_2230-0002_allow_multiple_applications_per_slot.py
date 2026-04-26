"""allow multiple applications per slot

Revision ID: 0002_slot_apps
Revises: 0001_initial
Create Date: 2026-04-25 22:30:00

"""

from typing import Sequence, Union

from alembic import op


revision: str = "0002_slot_apps"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE applications DROP CONSTRAINT IF EXISTS uq_applications_tournament_slot")


def downgrade() -> None:
    op.execute(
        "ALTER TABLE applications "
        "ADD CONSTRAINT uq_applications_tournament_slot UNIQUE (tournament_id, slot_no)"
    )
