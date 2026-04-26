from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.application import Application
from source.db.models.bracket import BracketSlot
from source.db.models.choises.enum import ApplicationStatus
from source.db.models.news import News
from source.db.models.tournament import Tournament
from source.db.models.user import User


class AdminReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_applications(self, status: ApplicationStatus | None = None, query: str = "") -> list[Application]:
        raise NotImplementedError()

    async def get_application(self, application_id: UUID) -> Application | None:
        raise NotImplementedError()

    async def get_slot(self, tournament_id: UUID, slot_no: int) -> BracketSlot | None:
        raise NotImplementedError()

    async def list_slot_applications(self, tournament_id: UUID, slot_no: int) -> list[Application]:
        raise NotImplementedError()

    async def list_users(self, query: str, team_query: str, limit: int) -> list[User]:
        raise NotImplementedError()

    async def list_user_ids(self) -> list[UUID]:
        raise NotImplementedError()

    async def get_user(self, user_id: UUID) -> User | None:
        raise NotImplementedError()

    async def get_news(self, news_id: UUID) -> News | None:
        raise NotImplementedError()

    async def get_tournament(self, tournament_id: UUID) -> Tournament | None:
        raise NotImplementedError()
