from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.achievement import UserAchievement
from source.db.models.notification import Notification
from source.db.models.team import Team, TeamInvite, TeamMember


class TeamGateway:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def add_team(self, team: Team) -> Team:
        raise NotImplementedError()

    async def add_member(self, member: TeamMember) -> TeamMember:
        raise NotImplementedError()

    async def add_invite(self, invite: TeamInvite) -> TeamInvite:
        raise NotImplementedError()

    async def add_notification(self, notification: Notification) -> Notification:
        raise NotImplementedError()

    async def add_user_achievement(self, achievement: UserAchievement) -> UserAchievement:
        raise NotImplementedError()

    async def delete_member(self, member: TeamMember) -> None:
        raise NotImplementedError()

    async def refresh_team_members(self, team: Team) -> None:
        raise NotImplementedError()
