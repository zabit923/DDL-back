from uuid import UUID
from datetime import datetime

from source.db.models.choises.enum import (
    ApplicationStatus,
    BoFormat,
    MatchStatus,
    SlotState,
    TournamentStatus,
)
from source.schemas.pydantic.news import NewsDTO
from source.schemas.pydantic.base import BaseSchema


class TournamentLinkDTO(BaseSchema):
    label: str
    url: str


class TournamentLocalizedDTO(BaseSchema):
    title: str | None = None
    description: str | None = None
    prize_pool: str | None = None
    links: dict[str, str] | None = None
    rules: list[str] | None = None
    matches: dict[str, str] | None = None


class BracketSlotDTO(BaseSchema):
    slot_no: int
    seed: str
    state: SlotState
    team_name: str | None = None
    application_id: UUID | None = None
    members: list[str] | None = None
    score: str | None = None


class MatchDTO(BaseSchema):
    id: UUID
    title: str
    team_a: str
    team_b: str
    score: str
    starts_at: datetime
    status: MatchStatus
    stream_url: str | None = None


class ApplicationDTO(BaseSchema):
    id: UUID
    tournament_slug: str
    slot_no: int
    team_id: UUID
    team_name: str
    captain_id: UUID
    members: list[str]
    status: ApplicationStatus
    created_at: datetime


class TournamentDetailDTO(BaseSchema):
    id: UUID
    slug: str
    title: str
    status: TournamentStatus
    bo_format: BoFormat
    starts_at: datetime
    prize_pool: str
    image_url: str
    registered_teams_count: int
    max_teams_count: int
    description: str
    localized: dict[str, TournamentLocalizedDTO] | None = None
    links: list[TournamentLinkDTO]
    bracket: list[BracketSlotDTO]
    rules: list[str]
    stream_links: list[TournamentLinkDTO]
    current_match: MatchDTO | None = None
    live_matches: list[MatchDTO]
    completed_matches: list[MatchDTO]
    winner_team: str | None = None
    final_score: str | None = None
    can_apply: bool
    my_application: ApplicationDTO | None = None


class CreateApplicationRequest(BaseSchema):
    slot_no: int
    team_id: UUID


class HomeDTO(BaseSchema):
    featured_tournament: TournamentDetailDTO
    latest_news: list[NewsDTO]
    counters: dict[str, int]
