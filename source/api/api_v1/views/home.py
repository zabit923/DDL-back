from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter

from source.api.queries.home.get import GetHomeQuery
from source.schemas.pydantic.tournaments import HomeDTO

router = APIRouter(tags=["Home"], prefix="/home", route_class=DishkaRoute)


@router.get("", response_model=HomeDTO)
async def get_home(
    query: FromDishka[GetHomeQuery],
    lang: str | None = None,
) -> HomeDTO:
    return await query.get_home()
