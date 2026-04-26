from dataclasses import dataclass

from fastapi import HTTPException, status

from source.api.dependency.tournaments.reader import TournamentReader
from source.db.models.choises.enum import TournamentStatus
from source.db.models.user import User
from source.schemas.pydantic.tournaments import TournamentDetailDTO
from source.services.serializers import serialize_tournament


@dataclass(slots=True, frozen=True)
class GetTournamentQuery:
    reader: TournamentReader

    async def list_tournaments(
        self,
        status_filter: TournamentStatus | None = None,
        user: User | None = None,
    ) -> list[TournamentDetailDTO]:
        tournaments = await self.reader.list_tournaments(status=status_filter)
        return [
            serialize_tournament(
                item,
                await self.reader.find_my_application(tournament=item, user=user),
            )
            for item in tournaments
        ]

    async def get_tournament(self, slug: str, user: User | None = None) -> TournamentDetailDTO:
        tournament = await self.reader.get_by_slug(slug)
        if not tournament:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tournament not found")
        return serialize_tournament(
            tournament,
            await self.reader.find_my_application(tournament=tournament, user=user),
        )
