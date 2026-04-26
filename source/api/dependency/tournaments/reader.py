from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.application import Application
from source.db.models.bracket import BracketSlot
from source.db.models.choises.enum import TournamentStatus
from source.db.models.team import Team
from source.db.models.tournament import Tournament
from source.db.models.user import User


class TournamentReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_tournaments(self, status: TournamentStatus | None = None) -> list[Tournament]:
        raise NotImplementedError()

    async def get_by_slug(self, slug: str) -> Tournament | None:
        raise NotImplementedError()

    async def get_by_id(self, tournament_id: UUID) -> Tournament | None:
        raise NotImplementedError()

    async def find_my_application(self, tournament: Tournament, user: User | None) -> Application | None:
        raise NotImplementedError()

    async def get_team(self, team_id: UUID) -> Team | None:
        raise NotImplementedError()

    async def get_slot(self, tournament_id: UUID, slot_no: int) -> BracketSlot | None:
        raise NotImplementedError()

    async def get_existing_application(self, tournament_id: UUID, team_id: UUID) -> Application | None:
        raise NotImplementedError()
