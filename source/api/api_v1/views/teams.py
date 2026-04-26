from uuid import UUID

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, status

from source.api.dependency.auth.verify import get_confirmed_user
from source.api.interactors.teams.interactor import TeamInteractor
from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO
from source.schemas.pydantic.teams import CreateTeamRequest, InviteTeamMemberRequest, RenameTeamRequest

router = APIRouter(tags=["Teams"], prefix="/teams", route_class=DishkaRoute)


@router.post("", response_model=ProfileDTO, status_code=status.HTTP_201_CREATED)
async def create_team(
    payload: CreateTeamRequest,
    interactor: FromDishka[TeamInteractor],
    user: User = Depends(get_confirmed_user),
) -> ProfileDTO:
    return await interactor.create_team(payload=payload, user=user)


@router.patch("/{team_id}", response_model=ProfileDTO)
async def rename_team(
    team_id: UUID,
    payload: RenameTeamRequest,
    interactor: FromDishka[TeamInteractor],
    user: User = Depends(get_confirmed_user),
) -> ProfileDTO:
    return await interactor.rename_team(team_id=team_id, payload=payload, user=user)


@router.post("/{team_id}/invites", response_model=ProfileDTO)
async def invite_member(
    team_id: UUID,
    payload: InviteTeamMemberRequest,
    interactor: FromDishka[TeamInteractor],
    user: User = Depends(get_confirmed_user),
) -> ProfileDTO:
    return await interactor.invite_member(team_id=team_id, payload=payload, user=user)


@router.delete("/{team_id}/members/{user_id}", response_model=ProfileDTO)
async def remove_member(
    team_id: UUID,
    user_id: UUID,
    interactor: FromDishka[TeamInteractor],
    user: User = Depends(get_confirmed_user),
) -> ProfileDTO:
    return await interactor.remove_member(team_id=team_id, user_id=user_id, user=user)


@router.post("/invites/{invite_id}/accept", response_model=ProfileDTO)
async def accept_invite(
    invite_id: UUID,
    interactor: FromDishka[TeamInteractor],
    user: User = Depends(get_confirmed_user),
) -> ProfileDTO:
    return await interactor.accept_invite(invite_id=invite_id, user=user)


@router.post("/invites/{invite_id}/decline", response_model=ProfileDTO)
async def decline_invite(
    invite_id: UUID,
    interactor: FromDishka[TeamInteractor],
    user: User = Depends(get_confirmed_user),
) -> ProfileDTO:
    return await interactor.decline_invite(invite_id=invite_id, user=user)
