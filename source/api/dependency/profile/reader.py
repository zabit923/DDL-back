from sqlalchemy.ext.asyncio import AsyncSession

from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO


class ProfileReader:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_profile(self, user: User) -> ProfileDTO:
        raise NotImplementedError()
