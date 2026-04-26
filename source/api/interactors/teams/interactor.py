from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status

from source.api.dependency.profile.reader import ProfileReader
from source.api.dependency.teams.gateway import TeamGateway
from source.api.dependency.teams.reader import TeamReader
from source.common.commiter import Commiter
from source.db.models.achievement import UserAchievement
from source.db.models.choises.enum import TeamInviteStatus, TeamMemberStatus
from source.db.models.notification import Notification
from source.db.models.team import Team, TeamInvite, TeamMember
from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO
from source.schemas.pydantic.teams import CreateTeamRequest, InviteTeamMemberRequest, RenameTeamRequest


class TeamInteractor:
    def __init__(
        self,
        reader: TeamReader,
        gateway: TeamGateway,
        profile_reader: ProfileReader,
        commiter: Commiter,
    ):
        self._reader = reader
        self._gateway = gateway
        self._profile_reader = profile_reader
        self._commiter = commiter

    async def create_team(self, payload: CreateTeamRequest, user: User) -> ProfileDTO:
        existing_team = await self._reader.get_user_team(user.id)
        if existing_team:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already has a team")

        team = await self._gateway.add_team(Team(name=payload.name.strip(), captain_id=user.id))
        await self._gateway.add_member(TeamMember(team_id=team.id, user_id=user.id, status=TeamMemberStatus.captain))
        await self._commiter.commit()
        return await self._profile_reader.get_profile(user)

    async def rename_team(self, team_id: UUID, payload: RenameTeamRequest, user: User) -> ProfileDTO:
        team = await self._get_captain_team(team_id=team_id, user=user)
        team.name = payload.name.strip()
        await self._commiter.commit()
        return await self._profile_reader.get_profile(user)

    async def invite_member(self, team_id: UUID, payload: InviteTeamMemberRequest, user: User) -> ProfileDTO:
        team = await self._get_captain_team(team_id=team_id, user=user)
        if len(team.members) >= 6:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Team roster is already full")

        invited_user = await self._reader.get_user_by_username(payload.username.strip())
        if not invited_user or invited_user.id == user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player not found")

        if any(member.user_id == invited_user.id for member in team.members):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Player is already in this team")

        await self._gateway.add_member(TeamMember(team_id=team.id, user_id=invited_user.id, status=TeamMemberStatus.invited))
        await self._gateway.add_invite(
            TeamInvite(
                team_id=team.id,
                invited_user_id=invited_user.id,
                invited_by_user_id=user.id,
                status=TeamInviteStatus.pending,
            )
        )
        await self._gateway.add_notification(
            Notification(
                recipient_id=invited_user.id,
                title=f"Invitation to {team.name}",
                body=f"{user.username} invited you to join {team.name}.",
                localized={
                    "ru": {
                        "title": f"Invayt v komandu {team.name}",
                        "body": f"{user.username} priglashaet vas prisoedinitsya k {team.name}.",
                    }
                },
                href="/profile",
            )
        )
        await self._gateway.add_notification(
            Notification(
                recipient_id=user.id,
                title=f"Invitation sent to {invited_user.username}",
                body=f"{invited_user.username} received an invitation to {team.name}.",
                localized={
                    "ru": {
                        "title": f"Invayt otpravlen {invited_user.username}",
                        "body": f"{invited_user.username} poluchil priglashenie v {team.name}.",
                    }
                },
                href="/profile",
            )
        )
        await self._gateway.refresh_team_members(team)
        await self._unlock_captain_achievement(user_id=user.id, team=team)
        await self._commiter.commit()
        return await self._profile_reader.get_profile(user)

    async def remove_member(self, team_id: UUID, user_id: UUID, user: User) -> ProfileDTO:
        team = await self._get_captain_team(team_id=team_id, user=user)
        if user_id == user.id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Captain cannot remove self")

        member = await self._reader.get_member(team_id=team.id, user_id=user_id)
        if not member:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team member not found")

        await self._gateway.delete_member(member)
        await self._gateway.add_notification(
            Notification(
                recipient_id=user_id,
                title=f"Removed from {team.name}",
                body=f"You were removed from {team.name}.",
                localized={
                    "ru": {
                        "title": f"Vy udaleny iz {team.name}",
                        "body": f"Kapitan udalil vas iz {team.name}.",
                    }
                },
                href="/profile",
            )
        )
        await self._commiter.commit()
        return await self._profile_reader.get_profile(user)

    async def accept_invite(self, invite_id: UUID, user: User) -> ProfileDTO:
        invite = await self._get_user_invite(invite_id=invite_id, user=user)
        member = await self._reader.get_member(team_id=invite.team_id, user_id=user.id)
        if member:
            member.status = TeamMemberStatus.active

        invite.status = TeamInviteStatus.accepted
        invite.responded_at = datetime.now(timezone.utc)
        await self._gateway.add_notification(
            Notification(
                recipient_id=invite.invited_by_user_id,
                title=f"{user.username} accepted team invitation",
                body=f"{user.username} joined the team.",
                localized={
                    "ru": {
                        "title": f"{user.username} prinyal invayt",
                        "body": f"{user.username} prisoedinilsya k komande.",
                    }
                },
                href="/profile",
            )
        )
        await self._commiter.commit()
        return await self._profile_reader.get_profile(user)

    async def decline_invite(self, invite_id: UUID, user: User) -> ProfileDTO:
        invite = await self._get_user_invite(invite_id=invite_id, user=user)
        member = await self._reader.get_member(team_id=invite.team_id, user_id=user.id)
        if member:
            await self._gateway.delete_member(member)

        invite.status = TeamInviteStatus.declined
        invite.responded_at = datetime.now(timezone.utc)
        await self._gateway.add_notification(
            Notification(
                recipient_id=invite.invited_by_user_id,
                title=f"{user.username} declined team invitation",
                body=f"{user.username} declined the invitation.",
                localized={
                    "ru": {
                        "title": f"{user.username} otklonil invayt",
                        "body": f"{user.username} otklonil priglashenie.",
                    }
                },
                href="/profile",
            )
        )
        await self._commiter.commit()
        return await self._profile_reader.get_profile(user)

    async def _get_captain_team(self, team_id: UUID, user: User) -> Team:
        team = await self._reader.get_team(team_id)
        if not team:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
        if team.captain_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only team captain can perform this action")
        return team

    async def _get_user_invite(self, invite_id: UUID, user: User) -> TeamInvite:
        invite = await self._reader.get_invite(invite_id=invite_id, user_id=user.id)
        if not invite:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invite not found")
        return invite

    async def _unlock_captain_achievement(self, user_id: UUID, team: Team) -> None:
        if len(team.members) < 6:
            return
        exists = await self._reader.get_user_achievement(user_id=user_id, achievement_id="captain")
        if not exists:
            await self._gateway.add_user_achievement(
                UserAchievement(
                    user_id=user_id,
                    achievement_id="captain",
                    unlocked_at=datetime.now(timezone.utc),
                )
            )
