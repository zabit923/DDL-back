from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends

from source.api.dependency.auth.verify import get_current_user
from source.api.queries.profile.get import GetProfileQuery
from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO

router = APIRouter(tags=["Profile"], prefix="/profile", route_class=DishkaRoute)


@router.get("", response_model=ProfileDTO)
async def get_profile(
    query: FromDishka[GetProfileQuery],
    user: User = Depends(get_current_user),
) -> ProfileDTO:
    return await query.get_profile(user)
