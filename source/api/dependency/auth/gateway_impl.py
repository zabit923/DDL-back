from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.auth.gateway import AuthGateway
from source.db.models.refresh_token import RefreshToken
from source.db.models.user import User


class AuthGatewayImpl(AuthGateway):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create_user(self, user: User) -> User:
        self._session.add(user)
        await self._session.flush()
        return user

    async def add_refresh_token(self, refresh_token: RefreshToken) -> RefreshToken:
        self._session.add(refresh_token)
        await self._session.flush()
        return refresh_token

    async def revoke_refresh_token(self, refresh_token: RefreshToken) -> None:
        refresh_token.revoked_at = datetime.now(timezone.utc)
        await self._session.flush()

    async def revoke_user_refresh_tokens(self, user_id: UUID) -> None:
        await self._session.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(timezone.utc))
        )

    async def confirm_telegram_user(self, user: User, chat_id: int) -> User:
        user = await self._session.merge(user)
        user.telegram_chat_id = chat_id
        user.telegram_confirmed_at = datetime.now(timezone.utc)
        user.telegram_confirmation_token = None
        await self._session.flush()
        return user
