from uuid import UUID
from datetime import datetime

from source.schemas.pydantic.base import BaseSchema


class NewsLocalizedDTO(BaseSchema):
    title: str | None = None
    teaser: str | None = None
    body: str | None = None


class NewsDTO(BaseSchema):
    id: UUID
    slug: str
    title: str
    teaser: str
    body: str
    published_at: datetime
    image_url: str
    localized: dict[str, NewsLocalizedDTO] | None = None
