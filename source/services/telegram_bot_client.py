import logging

import httpx

from source.config.settings import Settings
from source.db.models.user import User

logger = logging.getLogger(__name__)


async def notify_telegram_confirmation_request(config: Settings, user: User) -> None:
    if user.telegram_confirmed or not user.telegram_confirmation_token or not config.telegram.bot_internal_url:
        return

    url = config.telegram.bot_internal_url.rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            response = await client.post(
                f"{url}/confirmation-requests",
                json={
                    "userId": str(user.id),
                    "telegram": user.telegram,
                    "token": user.telegram_confirmation_token,
                },
                headers={"X-Bot-Secret": config.telegram.bot_internal_secret},
            )
        if response.status_code >= 400:
            logger.warning("Telegram bot confirmation request failed with HTTP %s", response.status_code)
    except httpx.HTTPError:
        logger.warning("Telegram bot confirmation request failed", exc_info=True)
