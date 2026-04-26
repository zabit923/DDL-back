from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.user import User


class UserReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def search(self, query: str, current_user_id: UUID, limit: int) -> list[User]:
        raise NotImplementedError()

    async def find_username_conflict(self, user_id: UUID, username: str) -> User | None:
        raise NotImplementedError()

    async def find_telegram_conflict(self, user_id: UUID, telegram: str) -> User | None:
        raise NotImplementedError()
