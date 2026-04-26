from dataclasses import dataclass

from source.api.dependency.profile.reader import ProfileReader
from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO


@dataclass(slots=True, frozen=True)
class GetProfileQuery:
    reader: ProfileReader

    async def get_profile(self, user: User) -> ProfileDTO:
        return await self.reader.get_profile(user)
