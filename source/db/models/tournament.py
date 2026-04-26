from typing import TYPE_CHECKING
from uuid import UUID
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum as SAEnum, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from source.db.models.base import Base
from source.db.models.choises.enum import BoFormat, TournamentLinkKind, TournamentStatus
from source.db.models.mixins.create_update import CreateUpdateMixin
from source.db.models.mixins.id_int_pk import UUIDPkMixin

if TYPE_CHECKING:
    from source.db.models.application import Application
    from source.db.models.bracket import BracketSlot
    from source.db.models.match import Match


class Tournament(UUIDPkMixin, CreateUpdateMixin, Base):
    __tablename__ = "tournaments"

    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    status: Mapped[TournamentStatus] = mapped_column(SAEnum(TournamentStatus, name="tournament_status"), index=True)
    bo_format: Mapped[BoFormat] = mapped_column(SAEnum(BoFormat, name="bo_format"))
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    prize_pool: Mapped[str] = mapped_column(String(120))
    image_url: Mapped[str] = mapped_column(String(1024))
    max_teams_count: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Text)
    can_apply: Mapped[bool] = mapped_column(Boolean, default=True)
    winner_team: Mapped[str | None] = mapped_column(String(120), nullable=True)
    final_score: Mapped[str | None] = mapped_column(String(32), nullable=True)

    links: Mapped[list["TournamentLink"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    rules: Mapped[list["TournamentRule"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    localizations: Mapped[list["TournamentLocalization"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    bracket: Mapped[list["BracketSlot"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    matches: Mapped[list["Match"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    applications: Mapped[list["Application"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")


class TournamentLink(UUIDPkMixin, Base):
    __tablename__ = "tournament_links"

    tournament_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(120))
    url: Mapped[str] = mapped_column(String(1024))
    kind: Mapped[TournamentLinkKind] = mapped_column(SAEnum(TournamentLinkKind, name="tournament_link_kind"), default=TournamentLinkKind.link)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    tournament: Mapped["Tournament"] = relationship(back_populates="links")


class TournamentRule(UUIDPkMixin, Base):
    __tablename__ = "tournament_rules"

    tournament_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    body: Mapped[str] = mapped_column(Text)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    tournament: Mapped["Tournament"] = relationship(back_populates="rules")


class TournamentLocalization(UUIDPkMixin, Base):
    __tablename__ = "tournament_localizations"
    __table_args__ = (UniqueConstraint("tournament_id", "language", name="uq_tournament_localizations_language"),)

    tournament_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    language: Mapped[str] = mapped_column(String(2))
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    prize_pool: Mapped[str | None] = mapped_column(String(120), nullable=True)
    links: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    rules: Mapped[list | None] = mapped_column(JSON, nullable=True)
    matches: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    tournament: Mapped["Tournament"] = relationship(back_populates="localizations")
