from uuid import UUID

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, File, UploadFile

from source.api.dependency.auth.verify import get_confirmed_user, get_current_user
from source.api.interactors.users.interactor import UserInteractor
from source.api.queries.users.search import SearchUsersQuery
from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO
from source.schemas.pydantic.users import AvatarUploadResponse, UpdateUserRequest, UserDTO

router = APIRouter(tags=["Users"], prefix="/users", route_class=DishkaRoute)


@router.patch("/me", response_model=ProfileDTO)
async def update_me(
    payload: UpdateUserRequest,
    interactor: FromDishka[UserInteractor],
    user: User = Depends(get_current_user),
) -> ProfileDTO:
    return await interactor.update_me(payload=payload, user=user)


@router.post("/me/avatar", response_model=AvatarUploadResponse)
async def upload_avatar(
    interactor: FromDishka[UserInteractor],
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
) -> AvatarUploadResponse:
    return await interactor.upload_avatar(file=file, user=user)


@router.get("/search", response_model=list[UserDTO])
async def search_users(
    query: FromDishka[SearchUsersQuery],
    q: str = "",
    limit: int = 6,
    user: User = Depends(get_confirmed_user),
) -> list[UserDTO]:
    return await query.search(query=q, limit=limit, user=user)
