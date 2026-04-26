from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.tournaments.gateway import TournamentGateway
from source.db.models.application import Application
from source.db.models.notification import Notification


class TournamentGatewayImpl(TournamentGateway):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def add_application(self, application: Application) -> Application:
        self._session.add(application)
        await self._session.flush()
        return application

    async def add_notification(self, notification: Notification) -> Notification:
        self._session.add(notification)
        await self._session.flush()
        return notification
