"""initial

Revision ID: 0001_initial
Revises:
Create Date: 2026-04-25 15:15:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from source.db.models import Base

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)
    achievements = sa.table(
        "achievements",
        sa.column("id", sa.String),
        sa.column("title", sa.String),
        sa.column("description", sa.String),
    )
    op.bulk_insert(
        achievements,
        [
            {
                "id": "first-win",
                "title": "First victory",
                "description": "Win your first tournament series.",
            },
            {
                "id": "ten-wins",
                "title": "10 wins",
                "description": "Reach ten team wins in official matches.",
            },
            {
                "id": "captain",
                "title": "Captain",
                "description": "Create your own team and invite a full roster.",
            },
        ],
    )


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
