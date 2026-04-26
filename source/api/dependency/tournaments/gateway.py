from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.application import Application
from source.db.models.notification import Notification


class TournamentGateway:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def add_application(self, application: Application) -> Application:
        raise NotImplementedError()

    async def add_notification(self, notification: Notification) -> Notification:
        raise NotImplementedError()
