from sqlalchemy.ext.asyncio import AsyncSession

from source.api.dependency.profile.reader import ProfileReader
from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO
from source.services.serializers import serialize_profile


class ProfileReaderImpl(ProfileReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_profile(self, user: User) -> ProfileDTO:
        return await serialize_profile(session=self._session, user=user)
