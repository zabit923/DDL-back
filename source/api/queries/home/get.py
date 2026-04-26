from dataclasses import dataclass

from fastapi import HTTPException, status

from source.api.dependency.news.reader import NewsReader
from source.api.dependency.tournaments.reader import TournamentReader
from source.db.models.application import Application
from source.db.models.choises.enum import TournamentStatus
from source.db.models.tournament import Tournament
from source.db.models.user import User
from source.schemas.pydantic.tournaments import HomeDTO
from source.services.serializers import count_table, serialize_news, serialize_tournament
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass(slots=True, frozen=True)
class GetHomeQuery:
    tournament_reader: TournamentReader
    news_reader: NewsReader
    session: AsyncSession

    async def get_home(self) -> HomeDTO:
        live_tournaments = await self.tournament_reader.list_tournaments(status=TournamentStatus.live)
        if live_tournaments:
            featured = sorted(live_tournaments, key=lambda item: item.starts_at, reverse=True)[0]
        else:
            all_tournaments = await self.tournament_reader.list_tournaments()
            if not all_tournaments:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No tournaments available")
            featured = sorted(all_tournaments, key=lambda item: item.starts_at)[0]

        latest_news = await self.news_reader.list_news(limit=3, offset=0)
        return HomeDTO(
            featured_tournament=serialize_tournament(featured),
            latest_news=[serialize_news(item) for item in latest_news],
            counters={
                "tournaments": await count_table(self.session, Tournament),
                "users": await count_table(self.session, User),
                "applications": await count_table(self.session, Application),
            },
        )
