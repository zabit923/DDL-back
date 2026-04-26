from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.refresh_token import RefreshToken
from source.db.models.user import User


class AuthReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        raise NotImplementedError()

    async def get_user_by_telegram(self, telegram: str) -> User | None:
        raise NotImplementedError()

    async def get_user_by_username_or_telegram(self, username: str, telegram: str) -> User | None:
        raise NotImplementedError()

    async def get_refresh_token(self, token_hash: str) -> RefreshToken | None:
        raise NotImplementedError()
