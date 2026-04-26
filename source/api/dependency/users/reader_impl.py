from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.users.reader import UserReader
from source.db.models.user import User


class UserReaderImpl(UserReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def search(self, query: str, current_user_id: UUID, limit: int) -> list[User]:
        return list(
            (
                await self._session.scalars(
                    select(User)
                    .where(
                        User.id != current_user_id,
                        User.username.ilike(f"%{query}%"),
                    )
                    .order_by(User.username.asc())
                    .limit(min(limit, 20))
                )
            ).all()
        )

    async def find_username_conflict(self, user_id: UUID, username: str) -> User | None:
        return await self._session.scalar(
            select(User).where(
                User.id != user_id,
                User.username == username,
            )
        )

    async def find_telegram_conflict(self, user_id: UUID, telegram: str) -> User | None:
        return await self._session.scalar(
            select(User).where(
                User.id != user_id,
                func.lower(User.telegram) == telegram.lower(),
            )
        )
