from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.notification import Notification


class NotificationReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_notifications(self, user_id: UUID, limit: int, offset: int) -> list[Notification]:
        raise NotImplementedError()

    async def unread_count(self, user_id: UUID) -> int:
        raise NotImplementedError()

    async def get_user_notification(self, notification_id: UUID, user_id: UUID) -> Notification | None:
        raise NotImplementedError()
