from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from source.api.dependency.auth.gateway import AuthGateway
from source.api.dependency.auth.reader import AuthReader
from source.common.commiter import Commiter
from source.config.settings import Settings
from source.db.models.refresh_token import RefreshToken
from source.db.models.user import User
from source.schemas.pydantic.auth import (
    AuthResponse,
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TelegramConfirmationResponse,
    TelegramConfirmationWebhookRequest,
)
from source.services.auth.password import hash_password, verify_password
from source.services.auth.tokens import create_access_token, create_refresh_token, hash_refresh_token
from source.services.serializers import serialize_user
from source.services.telegram_bot_client import notify_telegram_confirmation_request
from source.services.telegram_confirmation import (
    build_telegram_confirmation_url,
    create_telegram_confirmation_token,
)


class AuthInteractor:
    def __init__(
        self,
        reader: AuthReader,
        gateway: AuthGateway,
        commiter: Commiter,
        config: Settings,
    ):
        self._reader = reader
        self._gateway = gateway
        self._commiter = commiter
        self._config = config

    async def register(self, payload: RegisterRequest) -> AuthResponse:
        normalized_username = payload.username.strip()
        exists = await self._reader.get_user_by_username_or_telegram(
            username=normalized_username,
            telegram=payload.telegram,
        )
        if exists:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")

        user = await self._gateway.create_user(
            User(
                username=normalized_username,
                telegram=payload.telegram,
                telegram_confirmation_token=create_telegram_confirmation_token(),
                password_hash=hash_password(payload.password),
            )
        )
        response = await self._create_auth_response(user)
        await self._commiter.commit()
        await notify_telegram_confirmation_request(self._config, user)
        return response

    async def login(self, payload: LoginRequest) -> AuthResponse:
        user = await self._reader.get_user_by_telegram(payload.telegram)
        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Telegram username or password")

        response = await self._create_auth_response(user)
        await self._commiter.commit()
        await notify_telegram_confirmation_request(self._config, user)
        return response

    async def refresh(self, payload: RefreshTokenRequest) -> AuthResponse:
        refresh_token = await self._reader.get_refresh_token(hash_refresh_token(payload.refresh_token))
        if not refresh_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        await self._gateway.revoke_refresh_token(refresh_token)
        user = await self._reader.get_user_by_id(refresh_token.user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

        response = await self._create_auth_response(user)
        await self._commiter.commit()
        return response

    async def logout(self, user: User) -> None:
        await self._gateway.revoke_user_refresh_tokens(user.id)
        await self._commiter.commit()

    async def telegram_confirmation(self, user: User) -> TelegramConfirmationResponse:
        stored_user = await self._reader.get_user_by_id(user.id)
        if not stored_user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

        if stored_user.telegram_confirmed:
            return TelegramConfirmationResponse()
        if not stored_user.telegram_confirmation_token:
            stored_user.telegram_confirmation_token = create_telegram_confirmation_token()
            await self._commiter.commit()
        await notify_telegram_confirmation_request(self._config, stored_user)
        return TelegramConfirmationResponse(
            telegram_confirmation_url=build_telegram_confirmation_url(
                config=self._config,
                token=stored_user.telegram_confirmation_token,
            )
        )

    async def confirm_telegram_from_bot(self, payload: TelegramConfirmationWebhookRequest) -> None:
        user = await self._reader.get_user_by_id(payload.user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        if user.telegram_confirmed:
            return

        if not user.telegram_confirmation_token or user.telegram_confirmation_token != payload.token:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invalid confirmation token")

        if user.telegram.lower() != payload.telegram.lower():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Telegram username mismatch")

        try:
            await self._gateway.confirm_telegram_user(user=user, chat_id=payload.chat_id)
            await self._commiter.commit()
        except IntegrityError as error:
            await self._commiter.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Telegram chat already linked") from error

    async def _create_auth_response(self, user: User) -> AuthResponse:
        if not user.telegram_confirmed and not user.telegram_confirmation_token:
            user.telegram_confirmation_token = create_telegram_confirmation_token()

        access_token, expires_in = create_access_token(user.id)
        refresh_token, refresh_hash, refresh_expires_at = create_refresh_token()
        await self._gateway.add_refresh_token(
            RefreshToken(
                user_id=user.id,
                token_hash=refresh_hash,
                expires_at=refresh_expires_at,
            )
        )
        return AuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=expires_in,
            user=serialize_user(user),
            telegram_confirmation_url=build_telegram_confirmation_url(
                config=self._config,
                token=user.telegram_confirmation_token if not user.telegram_confirmed else None,
            ),
        )
