from datetime import datetime
from uuid import UUID

from pydantic import Field

from source.db.models.choises.enum import TeamMemberStatus
from source.schemas.pydantic.base import BaseSchema


class PendingTeamInviteDTO(BaseSchema):
    invite_id: UUID
    team_id: UUID
    team_name: str
    invited_by_user_id: UUID
    invited_by_username: str
    created_at: datetime


class TeamMemberDTO(BaseSchema):
    user_id: UUID
    username: str
    avatar_url: str | None = None
    status: TeamMemberStatus


class TeamDTO(BaseSchema):
    id: UUID
    name: str
    captain_id: UUID
    members: list[TeamMemberDTO]
    total_wins: int
    created_at: datetime


class CreateTeamRequest(BaseSchema):
    name: str = Field(min_length=2, max_length=80)


class RenameTeamRequest(BaseSchema):
    name: str = Field(min_length=2, max_length=80)


class InviteTeamMemberRequest(BaseSchema):
    username: str = Field(min_length=3, max_length=24, pattern=r"^[A-Za-z0-9_\-а-яА-ЯёЁ]+$")
