from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.users.gateway import UserGateway
from source.db.models.user import User
from source.services.telegram_confirmation import create_telegram_confirmation_token


class UserGatewayImpl(UserGateway):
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
        user = await self._session.merge(user)
        user.username = username
        user.telegram = telegram
        user.avatar_url = avatar_url
        if reset_telegram_confirmation:
            user.telegram_chat_id = None
            user.telegram_confirmed_at = None
            user.telegram_confirmation_token = create_telegram_confirmation_token()
        await self._session.flush()
        return user
