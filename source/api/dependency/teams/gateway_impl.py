from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.teams.gateway import TeamGateway
from source.db.models.achievement import UserAchievement
from source.db.models.notification import Notification
from source.db.models.team import Team, TeamInvite, TeamMember


class TeamGatewayImpl(TeamGateway):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def add_team(self, team: Team) -> Team:
        self._session.add(team)
        await self._session.flush()
        return team

    async def add_member(self, member: TeamMember) -> TeamMember:
        self._session.add(member)
        await self._session.flush()
        return member

    async def add_invite(self, invite: TeamInvite) -> TeamInvite:
        self._session.add(invite)
        await self._session.flush()
        return invite

    async def add_notification(self, notification: Notification) -> Notification:
        self._session.add(notification)
        await self._session.flush()
        return notification

    async def add_user_achievement(self, achievement: UserAchievement) -> UserAchievement:
        self._session.add(achievement)
        await self._session.flush()
        return achievement

    async def delete_member(self, member: TeamMember) -> None:
        await self._session.delete(member)
        await self._session.flush()

    async def refresh_team_members(self, team: Team) -> None:
        await self._session.refresh(team, attribute_names=["members"])
