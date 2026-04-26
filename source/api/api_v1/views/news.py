from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter

from source.api.queries.news.get import GetNewsQuery
from source.schemas.pydantic.news import NewsDTO

router = APIRouter(tags=["News"], prefix="/news", route_class=DishkaRoute)


@router.get("", response_model=list[NewsDTO])
async def list_news(
    query: FromDishka[GetNewsQuery],
    limit: int = 20,
    offset: int = 0,
    lang: str | None = None,
) -> list[NewsDTO]:
    return await query.list_news(limit=limit, offset=offset)


@router.get("/{slug}", response_model=NewsDTO)
async def get_news(
    slug: str,
    query: FromDishka[GetNewsQuery],
    lang: str | None = None,
) -> NewsDTO:
    return await query.get_news(slug)
