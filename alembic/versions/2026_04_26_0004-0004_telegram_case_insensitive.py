"""telegram case-insensitive uniqueness

Revision ID: 0004_telegram_ci
Revises: 0003_telegram_accounts
Create Date: 2026-04-26 00:04:00

"""

from typing import Sequence, Union

from alembic import op


revision: str = "0004_telegram_ci"
down_revision: Union[str, None] = "0003_telegram_accounts"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_users_telegram")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_telegram_lower ON users (LOWER(telegram))")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_users_telegram_lower")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_telegram ON users (telegram)")
