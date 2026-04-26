from sqlalchemy import delete, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.admin.gateway import AdminGateway
from source.db.models.application import Application
from source.db.models.bracket import BracketSlot
from source.db.models.choises.enum import SlotState
from source.db.models.news import News
from source.db.models.notification import Notification
from source.db.models.team import Team
from source.db.models.telegram_broadcast import TelegramBroadcast
from source.db.models.tournament import Tournament
from source.db.models.user import User


class AdminGatewayImpl(AdminGateway):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def add_news(self, news: News) -> News:
        self._session.add(news)
        await self._session.flush()
        return news

    async def delete_news(self, news: News) -> None:
        await self._session.delete(news)
        await self._session.flush()

    async def add_tournament(self, tournament: Tournament) -> Tournament:
        self._session.add(tournament)
        await self._session.flush()
        return tournament

    async def delete_tournament(self, tournament: Tournament) -> None:
        for application in list(tournament.applications):
            await self._session.delete(application)
        await self._session.delete(tournament)
        await self._session.flush()

    async def add_notification(self, notification: Notification) -> Notification:
        self._session.add(notification)
        await self._session.flush()
        return notification

    async def add_notifications(self, notifications: list[Notification]) -> None:
        if not notifications:
            return
        self._session.add_all(notifications)
        await self._session.flush()

    async def add_telegram_broadcast(self, broadcast: TelegramBroadcast) -> TelegramBroadcast:
        self._session.add(broadcast)
        await self._session.flush()
        return broadcast

    async def delete_user(self, user: User) -> None:
        captain_team_ids = select(Team.id).where(Team.captain_id == user.id)
        captain_application_ids = select(Application.id).where(Application.team_id.in_(captain_team_ids))

        await self._session.execute(
            update(BracketSlot)
            .where(
                or_(
                    BracketSlot.team_id.in_(captain_team_ids),
                    BracketSlot.application_id.in_(captain_application_ids),
                )
            )
            .values(
                state=SlotState.empty,
                team_id=None,
                application_id=None,
                score=None,
            )
        )
        await self._session.execute(delete(Team).where(Team.captain_id == user.id))
        await self._session.execute(delete(User).where(User.id == user.id))
        await self._session.flush()
