import secrets

from source.config.settings import Settings


def normalize_telegram_username(value: str) -> str:
    normalized = value.strip()
    if not normalized.lstrip("@").strip():
        raise ValueError("Telegram username is required")
    if not normalized.startswith("@"):
        normalized = f"@{normalized}"
    return normalized


def create_telegram_confirmation_token() -> str:
    return secrets.token_urlsafe(32)


def build_telegram_confirmation_url(config: Settings, token: str | None) -> str | None:
    bot_username = config.telegram.bot_username.strip().lstrip("@")
    if not bot_username or not token:
        return None
    return f"https://t.me/{bot_username}?start={token}"
