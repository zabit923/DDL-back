from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from source.db.models.achievement import Achievement, UserAchievement
from source.db.models.application import Application
from source.db.models.bracket import BracketSlot
from source.db.models.choises.enum import MatchStatus, SlotState, TeamInviteStatus, TournamentLinkKind
from source.db.models.match import Match
from source.db.models.news import News
from source.db.models.notification import Notification
from source.db.models.team import Team, TeamInvite, TeamMember
from source.db.models.tournament import Tournament
from source.db.models.user import User
from source.schemas.pydantic.news import NewsDTO, NewsLocalizedDTO
from source.schemas.pydantic.notifications import NotificationDTO
from source.schemas.pydantic.profile import AchievementDTO, ProfileDTO
from source.schemas.pydantic.teams import PendingTeamInviteDTO, TeamDTO, TeamMemberDTO
from source.schemas.pydantic.tournaments import (
    ApplicationDTO,
    BracketSlotDTO,
    MatchDTO,
    TournamentDetailDTO,
    TournamentLinkDTO,
    TournamentLocalizedDTO,
)
from source.schemas.pydantic.users import UserDTO


def serialize_user(user: User) -> UserDTO:
    return UserDTO.model_validate(user)


def serialize_news(news: News) -> NewsDTO:
    localized = {
        item.language: NewsLocalizedDTO(title=item.title, teaser=item.teaser, body=item.body)
        for item in news.localizations
    }
    return NewsDTO(
        id=news.id,
        slug=news.slug,
        title=news.title,
        teaser=news.teaser,
        body=news.body,
        published_at=news.published_at,
        image_url=news.image_url,
        localized=localized or None,
    )


def serialize_team(team: Team | None) -> TeamDTO | None:
    if not team:
        return None

    members = [
        TeamMemberDTO(
            user_id=member.user_id,
            username=member.user.username,
            avatar_url=member.user.avatar_url,
            status=member.status,
        )
        for member in sorted(team.members, key=lambda value: (value.status.value != "captain", value.created_date))
    ]
    return TeamDTO(
        id=team.id,
        name=team.name,
        captain_id=team.captain_id,
        members=members,
        total_wins=team.total_wins,
        created_at=team.created_date,
    )


async def get_user_team(session: AsyncSession, user_id: UUID) -> Team | None:
    result = await session.execute(
        select(Team)
        .join(TeamMember)
        .where(TeamMember.user_id == user_id)
        .options(selectinload(Team.members).selectinload(TeamMember.user))
    )
    return result.scalars().first()


async def serialize_profile(session: AsyncSession, user: User) -> ProfileDTO:
    team = await get_user_team(session, user.id)
    pending_invite_rows = (
        await session.scalars(
            select(TeamInvite)
            .where(
                TeamInvite.invited_user_id == user.id,
                TeamInvite.status == TeamInviteStatus.pending,
            )
            .order_by(TeamInvite.created_date.desc())
            .options(
                selectinload(TeamInvite.team),
                selectinload(TeamInvite.invited_by),
            )
        )
    ).all()
    achievement_rows = (await session.scalars(select(Achievement))).all()
    unlocked_rows = (
        await session.scalars(select(UserAchievement).where(UserAchievement.user_id == user.id))
    ).all()
    unlocked = {item.achievement_id: item.unlocked_at for item in unlocked_rows}

    achievements = [
        AchievementDTO(
            id=item.id,
            title=item.title,
            description=item.description,
            unlocked=item.id in unlocked,
            unlocked_at=unlocked.get(item.id),
        )
        for item in achievement_rows
    ]
    pending_invites = [
        PendingTeamInviteDTO(
            invite_id=item.id,
            team_id=item.team_id,
            team_name=item.team.name,
            invited_by_user_id=item.invited_by_user_id,
            invited_by_username=item.invited_by.username,
            created_at=item.created_date,
        )
        for item in pending_invite_rows
    ]
    return ProfileDTO(
        user=serialize_user(user),
        team=serialize_team(team),
        achievements=achievements,
        pending_invites=pending_invites,
    )


def serialize_application(application: Application) -> ApplicationDTO:
    team = application.team
    members = [member.user.username for member in team.members]
    return ApplicationDTO(
        id=application.id,
        tournament_slug=application.tournament.slug,
        slot_no=application.slot_no,
        team_id=team.id,
        team_name=team.name,
        captain_id=team.captain_id,
        members=members,
        status=application.status,
        created_at=application.created_date,
    )


def serialize_match(match: Match) -> MatchDTO:
    return MatchDTO(
        id=match.id,
        title=match.title,
        team_a=match.team_a_name,
        team_b=match.team_b_name,
        score=match.score,
        starts_at=match.starts_at,
        status=match.status,
        stream_url=match.stream_url,
    )


def serialize_bracket_slot(slot: BracketSlot) -> BracketSlotDTO:
    members = None
    team_name = None
    if slot.team:
        team_name = slot.team.name
        members = [member.user.username for member in slot.team.members]
    return BracketSlotDTO(
        slot_no=slot.slot_no,
        seed=slot.seed,
        state=slot.state,
        team_name=team_name,
        application_id=slot.application_id,
        members=members,
        score=slot.score,
    )


def serialize_tournament(tournament: Tournament, my_application: Application | None = None) -> TournamentDetailDTO:
    general_links = [
        TournamentLinkDTO(label=link.label, url=link.url)
        for link in sorted(tournament.links, key=lambda value: value.sort_order)
        if link.kind == TournamentLinkKind.link
    ]
    stream_links = [
        TournamentLinkDTO(label=link.label, url=link.url)
        for link in sorted(tournament.links, key=lambda value: value.sort_order)
        if link.kind == TournamentLinkKind.stream
    ]
    rules = [rule.body for rule in sorted(tournament.rules, key=lambda value: value.sort_order)]
    live_matches = [serialize_match(match) for match in tournament.matches if match.status == MatchStatus.live]
    completed_matches = [serialize_match(match) for match in tournament.matches if match.status == MatchStatus.finished]
    current_match = live_matches[0] if live_matches else None
    localized = {
        item.language: TournamentLocalizedDTO(
            title=item.title,
            description=item.description,
            prize_pool=item.prize_pool,
            links=item.links,
            rules=item.rules,
            matches=item.matches,
        )
        for item in tournament.localizations
    }
    registered_teams_count = len([slot for slot in tournament.bracket if slot.state != SlotState.empty])

    return TournamentDetailDTO(
        id=tournament.id,
        slug=tournament.slug,
        title=tournament.title,
        status=tournament.status,
        bo_format=tournament.bo_format,
        starts_at=tournament.starts_at,
        prize_pool=tournament.prize_pool,
        image_url=tournament.image_url,
        registered_teams_count=registered_teams_count,
        max_teams_count=tournament.max_teams_count,
        description=tournament.description,
        localized=localized or None,
        links=general_links,
        bracket=[serialize_bracket_slot(slot) for slot in sorted(tournament.bracket, key=lambda value: value.slot_no)],
        rules=rules,
        stream_links=stream_links,
        current_match=current_match,
        live_matches=live_matches,
        completed_matches=completed_matches,
        winner_team=tournament.winner_team,
        final_score=tournament.final_score,
        can_apply=tournament.can_apply,
        my_application=serialize_application(my_application) if my_application else None,
    )


def serialize_notification(notification: Notification) -> NotificationDTO:
    return NotificationDTO(
        id=notification.id,
        recipient_id=notification.recipient_id,
        title=notification.title,
        body=notification.body,
        localized=notification.localized,
        href=notification.href,
        created_at=notification.created_date,
        read=notification.read_at is not None,
    )


async def count_table(session: AsyncSession, model: type) -> int:
    return await session.scalar(select(func.count()).select_from(model)) or 0


TOURNAMENT_LOAD_OPTIONS = (
    selectinload(Tournament.links),
    selectinload(Tournament.rules),
    selectinload(Tournament.localizations),
    selectinload(Tournament.matches),
    selectinload(Tournament.applications)
    .selectinload(Application.team)
    .selectinload(Team.members)
    .selectinload(TeamMember.user),
    selectinload(Tournament.bracket)
    .selectinload(BracketSlot.team)
    .selectinload(Team.members)
    .selectinload(TeamMember.user),
)
