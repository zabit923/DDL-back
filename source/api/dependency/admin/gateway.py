from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.news import News
from source.db.models.notification import Notification
from source.db.models.telegram_broadcast import TelegramBroadcast
from source.db.models.tournament import Tournament
from source.db.models.user import User


class AdminGateway:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def add_news(self, news: News) -> News:
        raise NotImplementedError()

    async def delete_news(self, news: News) -> None:
        raise NotImplementedError()

    async def add_tournament(self, tournament: Tournament) -> Tournament:
        raise NotImplementedError()

    async def delete_tournament(self, tournament: Tournament) -> None:
        raise NotImplementedError()

    async def add_notification(self, notification: Notification) -> Notification:
        raise NotImplementedError()

    async def add_notifications(self, notifications: list[Notification]) -> None:
        raise NotImplementedError()

    async def add_telegram_broadcast(self, broadcast: TelegramBroadcast) -> TelegramBroadcast:
        raise NotImplementedError()

    async def delete_user(self, user: User) -> None:
        raise NotImplementedError()
