from typing import TYPE_CHECKING
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum as SAEnum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from source.db.models.base import Base
from source.db.models.choises.enum import AccountRole
from source.db.models.mixins.create_update import CreateUpdateMixin
from source.db.models.mixins.id_int_pk import UUIDPkMixin

if TYPE_CHECKING:
    from source.db.models.achievement import UserAchievement
    from source.db.models.notification import Notification
    from source.db.models.refresh_token import RefreshToken
    from source.db.models.team import Team, TeamInvite, TeamMember


class User(UUIDPkMixin, CreateUpdateMixin, Base):
    __tablename__ = "users"

    username: Mapped[str] = mapped_column(String(24), unique=True, index=True)
    telegram: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    telegram_chat_id: Mapped[int | None] = mapped_column(BigInteger, unique=True, index=True, nullable=True)
    telegram_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    telegram_confirmation_token: Mapped[str | None] = mapped_column(String(128), unique=True, index=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[AccountRole] = mapped_column(
        SAEnum(AccountRole, name="account_role"),
        default=AccountRole.user,
    )
    avatar_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(back_populates="user")
    team_memberships: Mapped[list["TeamMember"]] = relationship(back_populates="user")
    captain_teams: Mapped[list["Team"]] = relationship(back_populates="captain")
    sent_team_invites: Mapped[list["TeamInvite"]] = relationship(
        back_populates="invited_by",
        foreign_keys="TeamInvite.invited_by_user_id",
    )
    received_team_invites: Mapped[list["TeamInvite"]] = relationship(
        back_populates="invited_user",
        foreign_keys="TeamInvite.invited_user_id",
    )
    notifications: Mapped[list["Notification"]] = relationship(back_populates="recipient")
    achievements: Mapped[list["UserAchievement"]] = relationship(back_populates="user")

    @property
    def telegram_confirmed(self) -> bool:
        return self.telegram_confirmed_at is not None

    @property
    def admin(self) -> bool:
        return self.role in {AccountRole.admin, AccountRole.organizer}
