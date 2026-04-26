from typing import TYPE_CHECKING
from uuid import UUID
from datetime import datetime

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from source.db.models.base import Base
from source.db.models.choises.enum import MatchStatus
from source.db.models.mixins.id_int_pk import UUIDPkMixin

if TYPE_CHECKING:
    from source.db.models.tournament import Tournament


class Match(UUIDPkMixin, Base):
    __tablename__ = "matches"

    tournament_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(120))
    team_a_name: Mapped[str] = mapped_column(String(120))
    team_b_name: Mapped[str] = mapped_column(String(120))
    score: Mapped[str] = mapped_column(String(32), default="0:0")
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[MatchStatus] = mapped_column(SAEnum(MatchStatus, name="match_status"))
    stream_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    tournament: Mapped["Tournament"] = relationship(back_populates="matches")
