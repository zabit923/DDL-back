from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from source.api.dependency.teams.reader import TeamReader
from source.db.models.achievement import UserAchievement
from source.db.models.choises.enum import TeamInviteStatus
from source.db.models.team import Team, TeamInvite, TeamMember
from source.db.models.user import User


class TeamReaderImpl(TeamReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_user_team(self, user_id: UUID) -> Team | None:
        return await self._session.scalar(
            select(Team)
            .join(TeamMember)
            .where(TeamMember.user_id == user_id)
            .options(selectinload(Team.members).selectinload(TeamMember.user))
        )

    async def get_team(self, team_id: UUID) -> Team | None:
        return await self._session.scalar(
            select(Team)
            .where(Team.id == team_id)
            .options(selectinload(Team.members).selectinload(TeamMember.user))
        )

    async def get_user_by_username(self, username: str) -> User | None:
        return await self._session.scalar(select(User).where(User.username == username))

    async def get_member(self, team_id: UUID, user_id: UUID) -> TeamMember | None:
        return await self._session.scalar(
            select(TeamMember).where(TeamMember.team_id == team_id, TeamMember.user_id == user_id)
        )

    async def get_invite(self, invite_id: UUID, user_id: UUID) -> TeamInvite | None:
        return await self._session.scalar(
            select(TeamInvite).where(
                TeamInvite.id == invite_id,
                TeamInvite.invited_user_id == user_id,
                TeamInvite.status == TeamInviteStatus.pending,
            )
        )

    async def get_user_achievement(self, user_id: UUID, achievement_id: str) -> UserAchievement | None:
        return await self._session.scalar(
            select(UserAchievement).where(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == achievement_id,
            )
        )
