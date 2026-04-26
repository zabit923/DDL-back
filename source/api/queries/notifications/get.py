from dataclasses import dataclass

from source.api.dependency.notifications.reader import NotificationReader
from source.db.models.user import User
from source.schemas.pydantic.notifications import NotificationDTO, UnreadCountDTO
from source.services.serializers import serialize_notification


@dataclass(slots=True, frozen=True)
class GetNotificationsQuery:
    reader: NotificationReader

    async def list_notifications(self, user: User, limit: int = 50, offset: int = 0) -> list[NotificationDTO]:
        notifications = await self.reader.list_notifications(user_id=user.id, limit=limit, offset=offset)
        return [serialize_notification(item) for item in notifications]

    async def unread_count(self, user: User) -> UnreadCountDTO:
        return UnreadCountDTO(count=await self.reader.unread_count(user.id))
