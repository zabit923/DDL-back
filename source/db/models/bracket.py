from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Enum as SAEnum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from source.db.models.base import Base
from source.db.models.choises.enum import SlotState
from source.db.models.mixins.id_int_pk import UUIDPkMixin

if TYPE_CHECKING:
    from source.db.models.application import Application
    from source.db.models.team import Team
    from source.db.models.tournament import Tournament


class BracketSlot(UUIDPkMixin, Base):
    __tablename__ = "bracket_slots"
    __table_args__ = (UniqueConstraint("tournament_id", "slot_no", name="uq_bracket_slots_tournament_slot"),)

    tournament_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    slot_no: Mapped[int] = mapped_column(Integer)
    seed: Mapped[str] = mapped_column(String(40))
    state: Mapped[SlotState] = mapped_column(SAEnum(SlotState, name="slot_state"), default=SlotState.empty)
    team_id: Mapped[UUID | None] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True)
    application_id: Mapped[UUID | None] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("applications.id", ondelete="SET NULL"), nullable=True)
    score: Mapped[str | None] = mapped_column(String(32), nullable=True)

    tournament: Mapped["Tournament"] = relationship(back_populates="bracket")
    team: Mapped["Team | None"] = relationship()
    application: Mapped["Application | None"] = relationship(back_populates="slot", foreign_keys=[application_id])
