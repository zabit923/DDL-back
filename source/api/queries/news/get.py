from dataclasses import dataclass

from fastapi import HTTPException, status

from source.api.dependency.news.reader import NewsReader
from source.schemas.pydantic.news import NewsDTO
from source.services.serializers import serialize_news


@dataclass(slots=True, frozen=True)
class GetNewsQuery:
    reader: NewsReader

    async def list_news(self, limit: int = 20, offset: int = 0) -> list[NewsDTO]:
        return [serialize_news(item) for item in await self.reader.list_news(limit=limit, offset=offset)]

    async def get_news(self, slug: str) -> NewsDTO:
        item = await self.reader.get_by_slug(slug)
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="News not found")
        return serialize_news(item)
