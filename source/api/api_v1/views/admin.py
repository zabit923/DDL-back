from uuid import UUID

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, File, Response, UploadFile, status

from source.api.dependency.auth.verify import get_admin_user
from source.api.interactors.admin.interactor import AdminInteractor
from source.db.models.choises.enum import ApplicationStatus
from source.db.models.user import User
from source.schemas.pydantic.admin import (
    AdminApplicationActionRequest,
    AdminImageUploadResponse,
    AdminNewsCreateRequest,
    AdminNewsUpdateRequest,
    AdminTournamentCreateRequest,
    AdminTournamentUpdateRequest,
    AdminUserDTO,
)
from source.schemas.pydantic.news import NewsDTO
from source.schemas.pydantic.tournaments import ApplicationDTO, TournamentDetailDTO

router = APIRouter(tags=["Admin"], prefix="/admin", route_class=DishkaRoute)


@router.get("/applications", response_model=list[ApplicationDTO])
async def list_applications(
    interactor: FromDishka[AdminInteractor],
    status: ApplicationStatus | None = None,
    q: str = "",
    _: User = Depends(get_admin_user),
) -> list[ApplicationDTO]:
    return await interactor.list_applications(status_filter=status, query=q)


@router.get("/users", response_model=list[AdminUserDTO])
async def list_users(
    interactor: FromDishka[AdminInteractor],
    q: str = "",
    team: str = "",
    limit: int = 50,
    _: User = Depends(get_admin_user),
) -> list[AdminUserDTO]:
    return await interactor.list_users(query=q, team_query=team, limit=limit)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    response: Response,
    interactor: FromDishka[AdminInteractor],
    current_user: User = Depends(get_admin_user),
) -> Response:
    await interactor.delete_user(user_id=user_id, current_user_id=current_user.id)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post("/uploads/images", response_model=AdminImageUploadResponse)
async def upload_image(
    interactor: FromDishka[AdminInteractor],
    file: UploadFile = File(...),
    _: User = Depends(get_admin_user),
) -> AdminImageUploadResponse:
    return await interactor.upload_image(file=file)


@router.post("/applications/{application_id}/approve", response_model=ApplicationDTO)
async def approve_application(
    application_id: UUID,
    interactor: FromDishka[AdminInteractor],
    payload: AdminApplicationActionRequest | None = None,
    _: User = Depends(get_admin_user),
) -> ApplicationDTO:
    return await interactor.approve_application(application_id, payload or AdminApplicationActionRequest())


@router.post("/applications/{application_id}/reject", response_model=ApplicationDTO)
async def reject_application(
    application_id: UUID,
    interactor: FromDishka[AdminInteractor],
    payload: AdminApplicationActionRequest | None = None,
    _: User = Depends(get_admin_user),
) -> ApplicationDTO:
    return await interactor.reject_application(application_id, payload or AdminApplicationActionRequest())


@router.post("/news", response_model=NewsDTO, status_code=status.HTTP_201_CREATED)
async def create_news(
    payload: AdminNewsCreateRequest,
    interactor: FromDishka[AdminInteractor],
    _: User = Depends(get_admin_user),
) -> NewsDTO:
    return await interactor.create_news(payload)


@router.patch("/news/{news_id}", response_model=NewsDTO)
async def update_news(
    news_id: UUID,
    payload: AdminNewsUpdateRequest,
    interactor: FromDishka[AdminInteractor],
    _: User = Depends(get_admin_user),
) -> NewsDTO:
    return await interactor.update_news(news_id=news_id, payload=payload)


@router.delete("/news/{news_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_news(
    news_id: UUID,
    response: Response,
    interactor: FromDishka[AdminInteractor],
    _: User = Depends(get_admin_user),
) -> Response:
    await interactor.delete_news(news_id)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post("/tournaments", response_model=TournamentDetailDTO, status_code=status.HTTP_201_CREATED)
async def create_tournament(
    payload: AdminTournamentCreateRequest,
    interactor: FromDishka[AdminInteractor],
    _: User = Depends(get_admin_user),
) -> TournamentDetailDTO:
    return await interactor.create_tournament(payload)


@router.patch("/tournaments/{tournament_id}", response_model=TournamentDetailDTO)
async def update_tournament(
    tournament_id: UUID,
    payload: AdminTournamentUpdateRequest,
    interactor: FromDishka[AdminInteractor],
    _: User = Depends(get_admin_user),
) -> TournamentDetailDTO:
    return await interactor.update_tournament(tournament_id=tournament_id, payload=payload)


@router.delete("/tournaments/{tournament_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tournament(
    tournament_id: UUID,
    response: Response,
    interactor: FromDishka[AdminInteractor],
    _: User = Depends(get_admin_user),
) -> Response:
    await interactor.delete_tournament(tournament_id)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
