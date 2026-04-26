from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from source.api.dependency.admin.reader import AdminReader
from source.db.models.application import Application
from source.db.models.bracket import BracketSlot
from source.db.models.choises.enum import ApplicationStatus
from source.db.models.news import News
from source.db.models.team import Team, TeamMember
from source.db.models.tournament import Tournament
from source.db.models.user import User
from source.services.serializers import TOURNAMENT_LOAD_OPTIONS


APPLICATION_LOAD_OPTIONS = (
    selectinload(Application.tournament),
    selectinload(Application.team).selectinload(Team.members).selectinload(TeamMember.user),
)


class AdminReaderImpl(AdminReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_applications(self, status: ApplicationStatus | None = None, query: str = "") -> list[Application]:
        stmt = select(Application).options(*APPLICATION_LOAD_OPTIONS).order_by(Application.created_date.desc())
        if status:
            stmt = stmt.where(Application.status == status)
        normalized = query.strip()
        if normalized:
            stmt = stmt.join(Application.team).where(Team.name.ilike(f"%{normalized}%"))
        return list((await self._session.scalars(stmt)).unique().all())

    async def get_application(self, application_id: UUID) -> Application | None:
        return await self._session.scalar(
            select(Application)
            .where(Application.id == application_id)
            .options(
                *APPLICATION_LOAD_OPTIONS,
                selectinload(Application.slot).selectinload(BracketSlot.team),
            )
        )

    async def get_slot(self, tournament_id: UUID, slot_no: int) -> BracketSlot | None:
        return await self._session.scalar(
            select(BracketSlot)
            .where(
                BracketSlot.tournament_id == tournament_id,
                BracketSlot.slot_no == slot_no,
            )
            .options(selectinload(BracketSlot.team))
        )

    async def list_slot_applications(self, tournament_id: UUID, slot_no: int) -> list[Application]:
        stmt = (
            select(Application)
            .where(
                Application.tournament_id == tournament_id,
                Application.slot_no == slot_no,
            )
            .options(*APPLICATION_LOAD_OPTIONS)
            .order_by(Application.created_date.asc())
        )
        return list((await self._session.scalars(stmt)).unique().all())

    async def list_users(self, query: str, team_query: str, limit: int) -> list[User]:
        stmt = (
            select(User)
            .options(selectinload(User.team_memberships).selectinload(TeamMember.team))
            .order_by(User.created_date.desc())
            .limit(min(limit, 200))
        )
        normalized = query.strip()
        if normalized:
            stmt = stmt.where(
                or_(
                    User.username.ilike(f"%{normalized}%"),
                    User.telegram.ilike(f"%{normalized}%"),
                )
            )
        normalized_team = team_query.strip()
        if normalized_team:
            stmt = stmt.join(TeamMember, TeamMember.user_id == User.id).join(Team, Team.id == TeamMember.team_id).where(
                Team.name.ilike(f"%{normalized_team}%")
            )
        return list((await self._session.scalars(stmt)).unique().all())

    async def list_user_ids(self) -> list[UUID]:
        return list((await self._session.scalars(select(User.id))).all())

    async def get_user(self, user_id: UUID) -> User | None:
        return await self._session.scalar(select(User).where(User.id == user_id))

    async def get_news(self, news_id: UUID) -> News | None:
        return await self._session.scalar(
            select(News).where(News.id == news_id).options(selectinload(News.localizations))
        )

    async def get_tournament(self, tournament_id: UUID) -> Tournament | None:
        return await self._session.scalar(
            select(Tournament).where(Tournament.id == tournament_id).options(*TOURNAMENT_LOAD_OPTIONS)
        )
