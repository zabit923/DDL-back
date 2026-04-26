from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.achievement import UserAchievement
from source.db.models.team import Team, TeamInvite, TeamMember
from source.db.models.user import User


class TeamReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_user_team(self, user_id: UUID) -> Team | None:
        raise NotImplementedError()

    async def get_team(self, team_id: UUID) -> Team | None:
        raise NotImplementedError()

    async def get_user_by_username(self, username: str) -> User | None:
        raise NotImplementedError()

    async def get_member(self, team_id: UUID, user_id: UUID) -> TeamMember | None:
        raise NotImplementedError()

    async def get_invite(self, invite_id: UUID, user_id: UUID) -> TeamInvite | None:
        raise NotImplementedError()

    async def get_user_achievement(self, user_id: UUID, achievement_id: str) -> UserAchievement | None:
        raise NotImplementedError()
