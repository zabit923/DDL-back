from fastapi import HTTPException, UploadFile, status

from source.api.dependency.profile.reader import ProfileReader
from source.api.dependency.users.gateway import UserGateway
from source.api.dependency.users.reader import UserReader
from source.common.commiter import Commiter
from source.config.settings import Settings
from source.db.models.user import User
from source.schemas.pydantic.profile import ProfileDTO
from source.schemas.pydantic.users import AvatarUploadResponse, UpdateUserRequest
from source.services.telegram_bot_client import notify_telegram_confirmation_request
from source.services.uploads import save_image_upload


class UserInteractor:
    def __init__(
        self,
        reader: UserReader,
        gateway: UserGateway,
        profile_reader: ProfileReader,
        commiter: Commiter,
        config: Settings,
    ):
        self._reader = reader
        self._gateway = gateway
        self._profile_reader = profile_reader
        self._commiter = commiter
        self._config = config

    async def update_me(self, payload: UpdateUserRequest, user: User) -> ProfileDTO:
        normalized_username = payload.username.strip()
        normalized_telegram = payload.telegram or user.telegram
        exists = await self._reader.find_username_conflict(
            user_id=user.id,
            username=normalized_username,
        )
        if exists:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")

        exists = await self._reader.find_telegram_conflict(
            user_id=user.id,
            telegram=normalized_telegram,
        )
        if exists:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Telegram username already exists")

        reset_telegram_confirmation = normalized_telegram.lower() != user.telegram.lower()
        updated_user = await self._gateway.update_user(
            user=user,
            username=normalized_username,
            telegram=normalized_telegram,
            avatar_url=payload.avatar_url or None,
            reset_telegram_confirmation=reset_telegram_confirmation,
        )
        await self._commiter.commit()
        if reset_telegram_confirmation:
            await notify_telegram_confirmation_request(self._config, updated_user)
        return await self._profile_reader.get_profile(updated_user)

    async def upload_avatar(self, file: UploadFile, user: User) -> AvatarUploadResponse:
        avatar_url = await save_image_upload(
            file,
            directory=self._config.storage.avatar_storage_dir,
            public_storage_url=self._config.storage.public_storage_url,
            public_path="avatars",
            allowed_types=self._config.storage.allowed_avatar_types,
            max_size_bytes=self._config.storage.max_avatar_size_bytes,
            filename_stem=str(user.id),
        )
        return AvatarUploadResponse(avatar_url=avatar_url)
