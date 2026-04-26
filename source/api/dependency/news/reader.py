from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.news import News


class NewsReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_news(self, limit: int, offset: int) -> list[News]:
        raise NotImplementedError()

    async def get_by_slug(self, slug: str) -> News | None:
        raise NotImplementedError()
