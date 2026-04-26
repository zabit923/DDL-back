from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, status

from source.api.dependency.auth.verify import get_confirmed_user, get_optional_confirmed_user
from source.api.interactors.tournaments.submit_application import SubmitApplicationInteractor
from source.api.queries.tournaments.get import GetTournamentQuery
from source.db.models.choises.enum import TournamentStatus
from source.db.models.user import User
from source.schemas.pydantic.tournaments import CreateApplicationRequest, ApplicationDTO, TournamentDetailDTO

router = APIRouter(tags=["Tournaments"], prefix="/tournaments", route_class=DishkaRoute)


@router.get("", response_model=list[TournamentDetailDTO])
async def list_tournaments(
    query: FromDishka[GetTournamentQuery],
    status: TournamentStatus | None = None,
    lang: str | None = None,
    user: User | None = Depends(get_optional_confirmed_user),
) -> list[TournamentDetailDTO]:
    return await query.list_tournaments(status_filter=status, user=user)


@router.get("/{slug}", response_model=TournamentDetailDTO)
async def get_tournament(
    slug: str,
    query: FromDishka[GetTournamentQuery],
    lang: str | None = None,
    user: User | None = Depends(get_optional_confirmed_user),
) -> TournamentDetailDTO:
    return await query.get_tournament(slug=slug, user=user)


@router.post("/{slug}/applications", response_model=ApplicationDTO, status_code=status.HTTP_201_CREATED)
async def submit_application(
    slug: str,
    payload: CreateApplicationRequest,
    interactor: FromDishka[SubmitApplicationInteractor],
    user: User = Depends(get_confirmed_user),
) -> ApplicationDTO:
    return await interactor.submit(slug=slug, payload=payload, user=user)
