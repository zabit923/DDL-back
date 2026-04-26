from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, Header, HTTPException, Response, status

from source.api.dependency.auth.verify import get_current_user
from source.api.interactors.auth.interactor import AuthInteractor
from source.config.settings import Settings
from source.db.models.user import User
from source.schemas.pydantic.auth import (
    AuthResponse,
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TelegramConfirmationResponse,
    TelegramConfirmationWebhookRequest,
)
from source.schemas.pydantic.users import UserDTO
from source.services.serializers import serialize_user

router = APIRouter(tags=["Auth"], prefix="/auth", route_class=DishkaRoute)


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    interactor: FromDishka[AuthInteractor],
) -> AuthResponse:
    return await interactor.register(payload)


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    interactor: FromDishka[AuthInteractor],
) -> AuthResponse:
    return await interactor.login(payload)


@router.post("/refresh", response_model=AuthResponse)
async def refresh(
    payload: RefreshTokenRequest,
    interactor: FromDishka[AuthInteractor],
) -> AuthResponse:
    return await interactor.refresh(payload)


@router.get("/me", response_model=UserDTO)
async def me(user: User = Depends(get_current_user)) -> UserDTO:
    return serialize_user(user)


@router.get("/telegram-confirmation", response_model=TelegramConfirmationResponse)
async def telegram_confirmation(
    interactor: FromDishka[AuthInteractor],
    user: User = Depends(get_current_user),
) -> TelegramConfirmationResponse:
    return await interactor.telegram_confirmation(user)


@router.post("/telegram-confirmation/webhook", status_code=status.HTTP_204_NO_CONTENT)
async def telegram_confirmation_webhook(
    payload: TelegramConfirmationWebhookRequest,
    response: Response,
    interactor: FromDishka[AuthInteractor],
    config: FromDishka[Settings],
    x_bot_secret: str | None = Header(default=None),
) -> Response:
    if x_bot_secret != config.telegram.bot_internal_secret:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid bot secret")
    await interactor.confirm_telegram_from_bot(payload)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    interactor: FromDishka[AuthInteractor],
    user: User = Depends(get_current_user),
) -> Response:
    await interactor.logout(user)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
