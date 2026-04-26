from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from source.api.dependency.news.reader import NewsReader
from source.db.models.news import News


class NewsReaderImpl(NewsReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_news(self, limit: int, offset: int) -> list[News]:
        return list(
            (
                await self._session.scalars(
                    select(News)
                    .options(selectinload(News.localizations))
                    .order_by(News.published_at.desc())
                    .offset(offset)
                    .limit(min(limit, 100))
                )
            ).all()
        )

    async def get_by_slug(self, slug: str) -> News | None:
        return await self._session.scalar(
            select(News)
            .where(News.slug == slug)
            .options(selectinload(News.localizations))
        )
