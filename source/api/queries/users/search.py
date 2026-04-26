from dataclasses import dataclass

from source.api.dependency.users.reader import UserReader
from source.db.models.user import User
from source.schemas.pydantic.users import UserDTO
from source.services.serializers import serialize_user


@dataclass(slots=True, frozen=True)
class SearchUsersQuery:
    reader: UserReader

    async def search(self, query: str, limit: int, user: User) -> list[UserDTO]:
        normalized = query.strip()
        if not normalized:
            return []
        users = await self.reader.search(query=normalized, current_user_id=user.id, limit=limit)
        return [serialize_user(item) for item in users]
