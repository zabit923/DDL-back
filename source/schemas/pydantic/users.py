from uuid import UUID

from pydantic import Field, field_validator

from source.db.models.choises.enum import AccountRole
from source.schemas.pydantic.base import BaseSchema
from source.services.telegram_confirmation import normalize_telegram_username


class UserDTO(BaseSchema):
    id: UUID
    username: str
    telegram: str
    telegram_confirmed: bool = False
    admin: bool = False
    role: AccountRole
    avatar_url: str | None = None


class UpdateUserRequest(BaseSchema):
    username: str = Field(min_length=3, max_length=24, pattern=r"^[A-Za-z0-9_\-а-яА-ЯёЁ]+$")
    telegram: str | None = None
    avatar_url: str | None = None

    @field_validator("telegram")
    @classmethod
    def validate_telegram(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_telegram_username(value)


class AvatarUploadResponse(BaseSchema):
    avatar_url: str
