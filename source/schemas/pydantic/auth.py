from pydantic import Field, field_validator
from uuid import UUID

from source.schemas.pydantic.base import BaseSchema
from source.schemas.pydantic.users import UserDTO
from source.services.telegram_confirmation import normalize_telegram_username


class RegisterRequest(BaseSchema):
    username: str = Field(min_length=3, max_length=24, pattern=r"^[A-Za-z0-9_\-а-яА-ЯёЁ]+$")
    telegram: str
    password: str = Field(min_length=6)

    @field_validator("telegram")
    @classmethod
    def validate_telegram(cls, value: str) -> str:
        return normalize_telegram_username(value)


class LoginRequest(BaseSchema):
    telegram: str
    password: str = Field(min_length=4)

    @field_validator("telegram")
    @classmethod
    def validate_telegram(cls, value: str) -> str:
        return normalize_telegram_username(value)


class RefreshTokenRequest(BaseSchema):
    refresh_token: str


class TelegramConfirmationResponse(BaseSchema):
    telegram_confirmation_url: str | None = None


class TelegramConfirmationWebhookRequest(BaseSchema):
    user_id: UUID
    token: str
    telegram: str
    chat_id: int

    @field_validator("telegram")
    @classmethod
    def validate_telegram(cls, value: str) -> str:
        return normalize_telegram_username(value)


class AuthResponse(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserDTO
    telegram_confirmation_url: str | None = None
