from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.refresh_token import RefreshToken
from source.db.models.user import User


class AuthGateway:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create_user(self, user: User) -> User:
        raise NotImplementedError()

    async def add_refresh_token(self, refresh_token: RefreshToken) -> RefreshToken:
        raise NotImplementedError()

    async def revoke_refresh_token(self, refresh_token: RefreshToken) -> None:
        raise NotImplementedError()

    async def revoke_user_refresh_tokens(self, user_id: UUID) -> None:
        raise NotImplementedError()

    async def confirm_telegram_user(self, user: User, chat_id: int) -> User:
        raise NotImplementedError()
