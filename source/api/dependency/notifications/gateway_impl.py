from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.notifications.gateway import NotificationGateway
from source.db.models.notification import Notification


class NotificationGatewayImpl(NotificationGateway):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def mark_read(self, notification: Notification) -> Notification:
        notification.read_at = datetime.now(timezone.utc)
        await self._session.flush()
        return notification
