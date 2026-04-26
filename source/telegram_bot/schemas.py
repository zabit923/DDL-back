from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ConfirmationRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: UUID = Field(alias="userId")
    telegram: str
    token: str


class PendingConfirmation(BaseModel):
    user_id: UUID
    telegram: str
    token: str


class BotStatusResponse(BaseModel):
    status: str
