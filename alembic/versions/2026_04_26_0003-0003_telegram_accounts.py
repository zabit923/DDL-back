"""telegram accounts

Revision ID: 0003_telegram_accounts
Revises: 0002_slot_apps
Create Date: 2026-04-26 00:03:00

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0003_telegram_accounts"
down_revision: Union[str, None] = "0002_slot_apps"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "telegram_broadcasts",
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_date", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_date", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_telegram_broadcasts")),
        sa.UniqueConstraint("id", name=op.f("uq_telegram_broadcasts_id")),
    )
    op.create_index(
        op.f("ix_telegram_broadcasts_sent_at"),
        "telegram_broadcasts",
        ["sent_at"],
        unique=False,
    )

    op.add_column("users", sa.Column("telegram_chat_id", sa.BigInteger(), nullable=True))
    op.add_column("users", sa.Column("telegram_confirmed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("telegram_confirmation_token", sa.String(length=128), nullable=True))

    op.execute(
        """
        UPDATE users
        SET telegram = CONCAT('@ddl_', LEFT(REPLACE(id::text, '-', ''), 26))
        WHERE telegram IS NULL OR telegram = ''
        """
    )
    op.execute("UPDATE users SET telegram = CONCAT('@', telegram) WHERE telegram NOT LIKE '@%'")
    op.execute(
        """
        UPDATE users
        SET telegram = CONCAT('@ddl_', LEFT(REPLACE(id::text, '-', ''), 26))
        WHERE telegram !~* '^@[a-z0-9_]{5,32}$'
        """
    )
    op.execute(
        """
        WITH duplicates AS (
            SELECT id, ROW_NUMBER() OVER (PARTITION BY LOWER(telegram) ORDER BY id) AS row_no
            FROM users
        )
        UPDATE users
        SET telegram = CONCAT('@ddl_', LEFT(REPLACE(users.id::text, '-', ''), 26))
        FROM duplicates
        WHERE users.id = duplicates.id AND duplicates.row_no > 1
        """
    )
    op.execute("ALTER TABLE users ALTER COLUMN telegram SET NOT NULL")
    op.execute("ALTER TABLE users ALTER COLUMN telegram TYPE VARCHAR(33)")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_telegram_lower ON users (LOWER(telegram))")
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS ix_users_telegram_chat_id "
        "ON users (telegram_chat_id) WHERE telegram_chat_id IS NOT NULL"
    )
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS ix_users_telegram_confirmation_token "
        "ON users (telegram_confirmation_token) WHERE telegram_confirmation_token IS NOT NULL"
    )
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS email")


def downgrade() -> None:
    op.add_column("users", sa.Column("email", sa.String(length=255), nullable=True))
    op.execute("UPDATE users SET email = CONCAT(REPLACE(id::text, '-', ''), '@telegram.local') WHERE email IS NULL")
    op.execute("ALTER TABLE users ALTER COLUMN email SET NOT NULL")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users (email)")

    op.execute("DROP INDEX IF EXISTS ix_users_telegram_confirmation_token")
    op.execute("DROP INDEX IF EXISTS ix_users_telegram_chat_id")
    op.execute("DROP INDEX IF EXISTS ix_users_telegram")
    op.execute("DROP INDEX IF EXISTS ix_users_telegram_lower")
    op.drop_column("users", "telegram_confirmation_token")
    op.drop_column("users", "telegram_confirmed_at")
    op.drop_column("users", "telegram_chat_id")
    op.drop_index(op.f("ix_telegram_broadcasts_sent_at"), table_name="telegram_broadcasts")
    op.drop_table("telegram_broadcasts")
