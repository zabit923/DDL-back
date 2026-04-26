from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.notification import Notification


class NotificationGateway:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def mark_read(self, notification: Notification) -> Notification:
        raise NotImplementedError()
