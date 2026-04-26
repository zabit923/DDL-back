from uuid import UUID

from fastapi import HTTPException, status

from source.api.dependency.notifications.gateway import NotificationGateway
from source.api.dependency.notifications.reader import NotificationReader
from source.common.commiter import Commiter
from source.db.models.user import User


class NotificationInteractor:
    def __init__(
        self,
        reader: NotificationReader,
        gateway: NotificationGateway,
        commiter: Commiter,
    ):
        self._reader = reader
        self._gateway = gateway
        self._commiter = commiter

    async def mark_read(self, notification_id: UUID, user: User) -> None:
        notification = await self._reader.get_user_notification(notification_id=notification_id, user_id=user.id)
        if not notification:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        await self._gateway.mark_read(notification)
        await self._commiter.commit()
