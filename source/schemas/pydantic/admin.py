from datetime import datetime, timezone
from uuid import UUID

from pydantic import Field

from source.db.models.choises.enum import (
    AccountRole,
    ApplicationStatus,
    BoFormat,
    MatchStatus,
    SlotState,
    TournamentLinkKind,
    TournamentStatus,
)
from source.schemas.pydantic.base import BaseSchema
from source.schemas.pydantic.news import NewsLocalizedDTO
from source.schemas.pydantic.tournaments import TournamentLocalizedDTO


class AdminNewsCreateRequest(BaseSchema):
    slug: str = Field(min_length=1, max_length=120)
    title: str
    teaser: str
    body: str
    image_url: str
    published_at: datetime | None = None
    localized: dict[str, NewsLocalizedDTO] | None = None


class AdminNewsUpdateRequest(BaseSchema):
    slug: str | None = Field(default=None, min_length=1, max_length=120)
    title: str | None = None
    teaser: str | None = None
    body: str | None = None
    image_url: str | None = None
    published_at: datetime | None = None
    localized: dict[str, NewsLocalizedDTO] | None = None


class AdminImageUploadResponse(BaseSchema):
    image_url: str


class AdminTournamentLinkPayload(BaseSchema):
    label: str
    url: str
    kind: TournamentLinkKind = TournamentLinkKind.link
    sort_order: int = 0


class AdminTournamentRulePayload(BaseSchema):
    body: str
    sort_order: int = 0


class AdminBracketSlotPayload(BaseSchema):
    slot_no: int
    seed: str
    state: SlotState = SlotState.empty
    team_id: UUID | None = None
    application_id: UUID | None = None
    score: str | None = None


class AdminMatchPayload(BaseSchema):
    title: str
    team_a: str
    team_b: str
    score: str = "0:0"
    starts_at: datetime
    status: MatchStatus = MatchStatus.scheduled
    stream_url: str | None = None


class AdminTournamentCreateRequest(BaseSchema):
    slug: str = Field(min_length=1, max_length=120)
    title: str
    status: TournamentStatus = TournamentStatus.upcoming
    bo_format: BoFormat
    starts_at: datetime
    prize_pool: str
    image_url: str
    max_teams_count: int = Field(gt=0)
    description: str
    can_apply: bool = True
    winner_team: str | None = None
    final_score: str | None = None
    localized: dict[str, TournamentLocalizedDTO] | None = None
    links: list[AdminTournamentLinkPayload] = Field(default_factory=list)
    rules: list[AdminTournamentRulePayload] = Field(default_factory=list)
    bracket: list[AdminBracketSlotPayload] = Field(default_factory=list)
    matches: list[AdminMatchPayload] = Field(default_factory=list)


class AdminTournamentUpdateRequest(BaseSchema):
    slug: str | None = Field(default=None, min_length=1, max_length=120)
    title: str | None = None
    status: TournamentStatus | None = None
    bo_format: BoFormat | None = None
    starts_at: datetime | None = None
    prize_pool: str | None = None
    image_url: str | None = None
    max_teams_count: int | None = Field(default=None, gt=0)
    description: str | None = None
    can_apply: bool | None = None
    winner_team: str | None = None
    final_score: str | None = None
    localized: dict[str, TournamentLocalizedDTO] | None = None
    links: list[AdminTournamentLinkPayload] | None = None
    rules: list[AdminTournamentRulePayload] | None = None
    bracket: list[AdminBracketSlotPayload] | None = None
    matches: list[AdminMatchPayload] | None = None


class AdminApplicationActionRequest(BaseSchema):
    reason: str | None = None


class AdminUserDTO(BaseSchema):
    id: UUID
    username: str
    telegram: str
    telegram_confirmed: bool = False
    admin: bool = False
    role: AccountRole
    avatar_url: str | None = None
    team_id: UUID | None = None
    team_name: str | None = None
