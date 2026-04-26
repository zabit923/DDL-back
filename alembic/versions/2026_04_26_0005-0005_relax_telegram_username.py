"""relax telegram username

Revision ID: 0005_relax_telegram
Revises: 0004_telegram_ci
Create Date: 2026-04-26 13:05:00

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "0005_relax_telegram"
down_revision: Union[str, None] = "0004_telegram_ci"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("users", "telegram", existing_type=sa.String(length=33), type_=sa.String(length=255), existing_nullable=False)


def downgrade() -> None:
    op.alter_column("users", "telegram", existing_type=sa.String(length=255), type_=sa.String(length=33), existing_nullable=False)
