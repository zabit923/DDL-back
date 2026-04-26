from uuid import UUID
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SAEnum, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from source.db.models.base import Base
from source.db.models.choises.enum import ApplicationStatus
from source.db.models.mixins.create_update import CreateUpdateMixin
from source.db.models.mixins.id_int_pk import UUIDPkMixin

if TYPE_CHECKING:
    from source.db.models.bracket import BracketSlot
    from source.db.models.team import Team
    from source.db.models.tournament import Tournament


class Application(UUIDPkMixin, CreateUpdateMixin, Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("tournament_id", "team_id", name="uq_applications_tournament_team"),
    )

    tournament_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    team_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), index=True)
    slot_no: Mapped[int] = mapped_column(Integer)
    status: Mapped[ApplicationStatus] = mapped_column(SAEnum(ApplicationStatus, name="application_status"))

    tournament: Mapped["Tournament"] = relationship(back_populates="applications")
    team: Mapped["Team"] = relationship(back_populates="applications")
    slot: Mapped["BracketSlot | None"] = relationship(back_populates="application", foreign_keys="BracketSlot.application_id")
