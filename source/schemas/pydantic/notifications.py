from datetime import datetime
from uuid import UUID

from source.schemas.pydantic.base import BaseSchema


class NotificationLocalizedDTO(BaseSchema):
    title: str | None = None
    body: str | None = None


class NotificationDTO(BaseSchema):
    id: UUID
    recipient_id: UUID | None = None
    title: str
    body: str
    localized: dict[str, NotificationLocalizedDTO] | None = None
    href: str
    created_at: datetime
    read: bool


class UnreadCountDTO(BaseSchema):
    count: int


class NotificationWsMessage(BaseSchema):
    type: str
    payload: NotificationDTO
