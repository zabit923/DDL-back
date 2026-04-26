from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select

from source.db.db_helper import db_helper
from source.db.models.choises.enum import AccountRole
from source.db.models.user import User
from source.services.auth.tokens import decode_access_token

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    try:
        user_id = decode_access_token(credentials.credentials)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        ) from error

    async with db_helper.session_factory() as session:
        user = await session.scalar(select(User).where(User.id == user_id))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )
        return user


async def get_optional_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> User | None:
    if credentials is None:
        return None

    try:
        user_id = decode_access_token(credentials.credentials)
    except ValueError:
        return None

    async with db_helper.session_factory() as session:
        return await session.scalar(select(User).where(User.id == user_id))


async def get_confirmed_user(user: User = Depends(get_current_user)) -> User:
    if not user.telegram_confirmed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Telegram confirmation required")
    return user


async def get_optional_confirmed_user(user: User | None = Depends(get_optional_current_user)) -> User | None:
    if user is None or not user.telegram_confirmed:
        return None
    return user


async def get_admin_user(user: User = Depends(get_confirmed_user)) -> User:
    if user.role not in (AccountRole.admin, AccountRole.organizer):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin or organizer role required")
    return user
