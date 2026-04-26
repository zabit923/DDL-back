from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.user import User


class UserGateway:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def update_user(
        self,
        user: User,
        username: str,
        telegram: str,
        avatar_url: str | None,
        reset_telegram_confirmation: bool,
    ) -> User:
        raise NotImplementedError()
