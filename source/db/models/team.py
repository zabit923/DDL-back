from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from source.db.models.base import Base
from source.db.models.choises.enum import TeamInviteStatus, TeamMemberStatus
from source.db.models.mixins.create_update import CreateUpdateMixin
from source.db.models.mixins.id_int_pk import UUIDPkMixin

if TYPE_CHECKING:
    from source.db.models.application import Application
    from source.db.models.user import User


class Team(UUIDPkMixin, CreateUpdateMixin, Base):
    __tablename__ = "teams"

    name: Mapped[str] = mapped_column(String(80), index=True)
    captain_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), index=True)
    total_wins: Mapped[int] = mapped_column(Integer, default=0)

    captain: Mapped["User"] = relationship(back_populates="captain_teams")
    members: Mapped[list["TeamMember"]] = relationship(back_populates="team", cascade="all, delete-orphan")
    invites: Mapped[list["TeamInvite"]] = relationship(back_populates="team", cascade="all, delete-orphan")
    applications: Mapped[list["Application"]] = relationship(back_populates="team")


class TeamMember(Base):
    __tablename__ = "team_members"

    team_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    status: Mapped[TeamMemberStatus] = mapped_column(SAEnum(TeamMemberStatus, name="team_member_status"))
    created_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    team: Mapped["Team"] = relationship(back_populates="members")
    user: Mapped["User"] = relationship(back_populates="team_memberships")


class TeamInvite(UUIDPkMixin, CreateUpdateMixin, Base):
    __tablename__ = "team_invites"
    __table_args__ = (UniqueConstraint("team_id", "invited_user_id", "status", name="uq_team_invites_active"),)

    team_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), index=True)
    invited_user_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    invited_by_user_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    status: Mapped[TeamInviteStatus] = mapped_column(SAEnum(TeamInviteStatus, name="team_invite_status"), default=TeamInviteStatus.pending)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    team: Mapped["Team"] = relationship(back_populates="invites")
    invited_user: Mapped["User"] = relationship(back_populates="received_team_invites", foreign_keys=[invited_user_id])
    invited_by: Mapped["User"] = relationship(back_populates="sent_team_invites", foreign_keys=[invited_by_user_id])
