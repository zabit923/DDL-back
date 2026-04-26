from datetime import datetime

from source.schemas.pydantic.base import BaseSchema
from source.schemas.pydantic.teams import PendingTeamInviteDTO, TeamDTO
from source.schemas.pydantic.users import UserDTO


class AchievementDTO(BaseSchema):
    id: str
    title: str
    description: str
    unlocked: bool
    unlocked_at: datetime | None = None


class ProfileDTO(BaseSchema):
    user: UserDTO
    team: TeamDTO | None
    achievements: list[AchievementDTO]
    pending_invites: list[PendingTeamInviteDTO]
