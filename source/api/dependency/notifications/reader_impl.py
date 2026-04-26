from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.notifications.reader import NotificationReader
from source.db.models.notification import Notification


class NotificationReaderImpl(NotificationReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_notifications(self, user_id: UUID, limit: int, offset: int) -> list[Notification]:
        return list(
            (
                await self._session.scalars(
                    select(Notification)
                    .where(Notification.recipient_id == user_id)
                    .order_by(Notification.created_date.desc())
                    .offset(offset)
                    .limit(min(limit, 100))
                )
            ).all()
        )

    async def unread_count(self, user_id: UUID) -> int:
        return await self._session.scalar(
            select(func.count())
            .select_from(Notification)
            .where(Notification.recipient_id == user_id, Notification.read_at.is_(None))
        ) or 0

    async def get_user_notification(self, notification_id: UUID, user_id: UUID) -> Notification | None:
        return await self._session.scalar(
            select(Notification).where(Notification.id == notification_id, Notification.recipient_id == user_id)
        )
