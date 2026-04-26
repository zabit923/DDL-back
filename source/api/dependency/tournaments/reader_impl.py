from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from source.api.dependency.tournaments.reader import TournamentReader
from source.db.models.application import Application
from source.db.models.bracket import BracketSlot
from source.db.models.choises.enum import TournamentStatus
from source.db.models.team import Team, TeamMember
from source.db.models.tournament import Tournament
from source.db.models.user import User
from source.services.serializers import TOURNAMENT_LOAD_OPTIONS


class TournamentReaderImpl(TournamentReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_tournaments(self, status: TournamentStatus | None = None) -> list[Tournament]:
        stmt = select(Tournament).options(*TOURNAMENT_LOAD_OPTIONS).order_by(Tournament.starts_at.asc())
        if status:
            stmt = stmt.where(Tournament.status == status)
        return list((await self._session.scalars(stmt)).unique().all())

    async def get_by_slug(self, slug: str) -> Tournament | None:
        return await self._session.scalar(
            select(Tournament).where(Tournament.slug == slug).options(*TOURNAMENT_LOAD_OPTIONS)
        )

    async def get_by_id(self, tournament_id: UUID) -> Tournament | None:
        return await self._session.scalar(
            select(Tournament).where(Tournament.id == tournament_id).options(*TOURNAMENT_LOAD_OPTIONS)
        )

    async def find_my_application(self, tournament: Tournament, user: User | None) -> Application | None:
        if not user:
            return None
        result = await self._session.scalars(
            select(Application)
            .join(Application.team)
            .join(TeamMember, TeamMember.team_id == Application.team_id)
            .where(Application.tournament_id == tournament.id, TeamMember.user_id == user.id)
        )
        return result.first()

    async def get_team(self, team_id: UUID) -> Team | None:
        return await self._session.scalar(
            select(Team)
            .where(Team.id == team_id)
            .options(selectinload(Team.members).selectinload(TeamMember.user))
        )

    async def get_slot(self, tournament_id: UUID, slot_no: int) -> BracketSlot | None:
        return await self._session.scalar(
            select(BracketSlot).where(
                BracketSlot.tournament_id == tournament_id,
                BracketSlot.slot_no == slot_no,
            )
        )

    async def get_existing_application(self, tournament_id: UUID, team_id: UUID) -> Application | None:
        return await self._session.scalar(
            select(Application).where(
                Application.tournament_id == tournament_id,
                Application.team_id == team_id,
            )
        )
