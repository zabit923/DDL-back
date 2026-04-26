from datetime import datetime, timedelta, timezone
from uuid import UUID
import hashlib
import secrets

from jose import JWTError, jwt

from source.config.settings import settings


def create_access_token(user_id: UUID) -> tuple[str, int]:
    expires_delta = timedelta(minutes=settings.jwt_token.access_expire_minutes)
    expire = datetime.now(timezone.utc) + expires_delta
    payload = {
        "sub": str(user_id),
        "type": "access",
        "exp": expire,
    }
    token = jwt.encode(
        payload,
        settings.jwt_token.secret,
        algorithm=settings.jwt_token.algorithm,
    )
    return token, int(expires_delta.total_seconds())


def decode_access_token(token: str) -> UUID:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_token.secret,
            algorithms=[settings.jwt_token.algorithm],
        )
    except JWTError as error:
        raise ValueError("Invalid token") from error

    if payload.get("type") != "access":
        raise ValueError("Invalid token type")

    subject = payload.get("sub")
    if not subject:
        raise ValueError("Token subject is missing")

    return UUID(subject)


def create_refresh_token() -> tuple[str, str, datetime]:
    token = secrets.token_urlsafe(64)
    token_hash = hash_refresh_token(token)
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.jwt_token.refresh_expire_days)
    return token, token_hash, expires_at


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
