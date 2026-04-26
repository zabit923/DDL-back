from typing import TYPE_CHECKING
from uuid import UUID
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from source.db.models.base import Base
from source.db.models.mixins.create_update import CreateUpdateMixin
from source.db.models.mixins.id_int_pk import UUIDPkMixin

if TYPE_CHECKING:
    from source.db.models.news import News


class News(UUIDPkMixin, CreateUpdateMixin, Base):
    __tablename__ = "news"

    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    teaser: Mapped[str] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    image_url: Mapped[str] = mapped_column(String(1024))
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)

    localizations: Mapped[list["NewsLocalization"]] = relationship(back_populates="news", cascade="all, delete-orphan")


class NewsLocalization(UUIDPkMixin, Base):
    __tablename__ = "news_localizations"
    __table_args__ = (UniqueConstraint("news_id", "language", name="uq_news_localizations_language"),)

    news_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("news.id", ondelete="CASCADE"), index=True)
    language: Mapped[str] = mapped_column(String(2))
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    teaser: Mapped[str | None] = mapped_column(Text, nullable=True)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)

    news: Mapped["News"] = relationship(back_populates="localizations")
