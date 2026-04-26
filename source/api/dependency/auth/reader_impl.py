from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.auth.reader import AuthReader
from source.db.models.refresh_token import RefreshToken
from source.db.models.user import User


class AuthReaderImpl(AuthReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        return await self._session.scalar(select(User).where(User.id == user_id))

    async def get_user_by_telegram(self, telegram: str) -> User | None:
        return await self._session.scalar(select(User).where(func.lower(User.telegram) == telegram.lower()))

    async def get_user_by_username_or_telegram(self, username: str, telegram: str) -> User | None:
        return await self._session.scalar(
            select(User).where(or_(func.lower(User.telegram) == telegram.lower(), User.username == username))
        )

    async def get_refresh_token(self, token_hash: str) -> RefreshToken | None:
        return await self._session.scalar(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.revoked_at.is_(None),
                RefreshToken.expires_at > datetime.now(timezone.utc),
            )
        )
