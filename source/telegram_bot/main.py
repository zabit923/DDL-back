import asyncio
import logging
from datetime import datetime, timezone
from html import escape

import httpx
import uvicorn
from fastapi import FastAPI, Header, HTTPException, status
from sqlalchemy import func, select

from source.db.models.telegram_broadcast import TelegramBroadcast
from source.db.models.user import User
from source.telegram_bot.database import session_factory
from source.telegram_bot.schemas import BotStatusResponse, ConfirmationRequest, PendingConfirmation
from source.telegram_bot.settings import settings

logger = logging.getLogger("ddl-telegram-bot")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

api = FastAPI(title="DDL Telegram Bot Internal API")

pending_by_telegram: dict[str, PendingConfirmation] = {}
pending_by_token: dict[str, PendingConfirmation] = {}


@api.post("/confirmation-requests", response_model=BotStatusResponse)
async def create_confirmation_request(
    payload: ConfirmationRequest,
    x_bot_secret: str | None = Header(default=None),
) -> BotStatusResponse:
    verify_internal_secret(x_bot_secret)
    request = PendingConfirmation(
        user_id=payload.user_id,
        telegram=display_telegram(payload.telegram),
        token=payload.token,
    )
    cache_confirmation_request(request)
    logger.info("Waiting Telegram confirmation for user %s (%s)", request.user_id, normalize_telegram(request.telegram))
    return BotStatusResponse(status="waiting")


async def main() -> None:
    await asyncio.gather(run_internal_api(), run_bot_loop())


async def run_internal_api() -> None:
    config = uvicorn.Config(
        api,
        host=settings.host,
        port=settings.port,
        log_level="info",
    )
    server = uvicorn.Server(config)
    await server.serve()


async def run_bot_loop() -> None:
    offset: int | None = None
    base_url = f"https://api.telegram.org/bot{settings.token}"
    logger.info("Telegram bot started")

    async with httpx.AsyncClient(timeout=35) as client:
        while True:
            try:
                offset = await poll_updates(client=client, base_url=base_url, offset=offset)
                await process_pending_broadcasts(client=client, base_url=base_url)
            except RuntimeError as error:
                logger.error("%s", error)
                await asyncio.sleep(max(settings.poll_interval_seconds, 5))
            except Exception:
                logger.exception("Bot loop failed")
                await asyncio.sleep(settings.poll_interval_seconds)


async def poll_updates(client: httpx.AsyncClient, base_url: str, offset: int | None) -> int | None:
    response = await client.get(
        f"{base_url}/getUpdates",
        params={"timeout": 30, "offset": offset},
    )
    raise_for_telegram_status(response, "getUpdates")
    payload = response.json()

    for update in payload.get("result", []):
        offset = update["update_id"] + 1
        await handle_update(client, base_url, update)

    return offset


async def handle_update(client: httpx.AsyncClient, base_url: str, update: dict) -> None:
    message = update.get("message")
    if not message:
        return

    text_value = message.get("text") or ""
    chat = message.get("chat") or {}
    sender = message.get("from") or {}
    chat_id = chat.get("id")
    if not chat_id:
        return

    if not text_value.startswith("/start"):
        await send_message(
            client,
            base_url,
            chat_id,
            "<b>Подтверждение DDL</b>\n\nОткройте ссылку подтверждения с сайта или отправьте /start.",
            parse_mode="HTML",
        )
        return

    parts = text_value.split(maxsplit=1)
    token = parts[1].strip() if len(parts) == 2 else None
    result = await confirm_account(
        token=token,
        chat_id=int(chat_id),
        telegram_username=sender.get("username"),
    )
    await send_message(client, base_url, chat_id, result, parse_mode="HTML")


async def confirm_account(token: str | None, chat_id: int, telegram_username: str | None) -> str:
    if not telegram_username:
        return (
            "<b>Не удалось подтвердить аккаунт</b>\n\n"
            "У вашего Telegram-аккаунта нет username. Установите username в Telegram и откройте ссылку еще раз."
        )

    actual_telegram = display_telegram(telegram_username)
    request = await resolve_confirmation_request(token=token, telegram_username=telegram_username)
    if not request:
        return (
            "<b>Заявка на подтверждение не найдена</b>\n\n"
            "Вернитесь на сайт, войдите в аккаунт и нажмите ссылку подтверждения еще раз."
        )

    expected_telegram = normalize_telegram(request.telegram)
    if normalize_telegram(actual_telegram) != expected_telegram:
        return (
            "<b>Telegram не совпадает</b>\n\n"
            f"На сайте указан <b>{escape(request.telegram)}</b>, а вы открыли бота как <b>{escape(actual_telegram)}</b>.\n"
            "Измените Telegram в профиле или откройте ссылку нужным аккаунтом."
        )

    confirmed = await notify_backend_confirmation(request=request, chat_id=chat_id, telegram=actual_telegram)
    if not confirmed:
        return (
            "<b>Не удалось завершить подтверждение</b>\n\n"
            "Бот получил ваш Telegram, но backend не принял подтверждение. Попробуйте еще раз через несколько секунд."
        )

    forget_confirmation_request(request)
    return (
        "<b>Аккаунт подтвержден</b>\n\n"
        f"Telegram <b>{escape(actual_telegram)}</b> привязан к вашему профилю DeadLock League.\n"
        "Вернитесь на сайт: напоминание и ограничения исчезнут автоматически."
    )


async def resolve_confirmation_request(token: str | None, telegram_username: str) -> PendingConfirmation | None:
    if token:
        request = await load_confirmation_by_token(token)
        if request:
            cache_confirmation_request(request)
            return request
        pending_by_token.pop(token, None)

    telegram_key = normalize_telegram(telegram_username)
    request = await load_confirmation_by_telegram(telegram_key)
    if request:
        cache_confirmation_request(request)
        return request

    request = pending_by_telegram.get(telegram_key)
    if request:
        forget_confirmation_request(request)
    return None


async def load_confirmation_by_token(token: str) -> PendingConfirmation | None:
    async with session_factory() as session:
        user = await session.scalar(select(User).where(User.telegram_confirmation_token == token))

    return user_to_confirmation(user)


async def load_confirmation_by_telegram(telegram: str) -> PendingConfirmation | None:
    async with session_factory() as session:
        user = await session.scalar(
            select(User)
            .where(
                func.lower(User.telegram) == telegram,
                User.telegram_confirmation_token.is_not(None),
                User.telegram_confirmed_at.is_(None),
            )
            .order_by(User.updated_date.desc())
            .limit(1)
        )

    return user_to_confirmation(user)


async def notify_backend_confirmation(request: PendingConfirmation, chat_id: int, telegram: str) -> bool:
    url = settings.backend_internal_url.rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.post(
                f"{url}/auth/telegram-confirmation/webhook",
                json={
                    "userId": str(request.user_id),
                    "token": request.token,
                    "telegram": telegram,
                    "chatId": chat_id,
                },
                headers={"X-Bot-Secret": settings.internal_secret},
            )
        if response.status_code == status.HTTP_204_NO_CONTENT:
            return True
        logger.warning("Backend confirmation webhook failed with HTTP %s", response.status_code)
    except httpx.HTTPError:
        logger.warning("Backend confirmation webhook request failed", exc_info=True)
    return False


async def process_pending_broadcasts(client: httpx.AsyncClient, base_url: str) -> None:
    async with session_factory() as session:
        broadcasts = (
            await session.scalars(
                select(TelegramBroadcast)
                .where(TelegramBroadcast.sent_at.is_(None))
                .order_by(TelegramBroadcast.created_date.asc())
                .limit(10)
            )
        ).all()

        if not broadcasts:
            return

        chat_ids = (
            await session.scalars(
                select(User.telegram_chat_id).where(
                    User.telegram_chat_id.is_not(None),
                    User.telegram_confirmed_at.is_not(None),
                )
            )
        ).all()

        for broadcast in broadcasts:
            sent_count = 0
            for chat_id in chat_ids:
                if await send_message(client, base_url, int(chat_id), broadcast.body):
                    sent_count += 1
                await asyncio.sleep(0.05)

            broadcast.sent_at = datetime.now(timezone.utc)
            await session.commit()
            logger.info("Broadcast %s sent to %s chats", broadcast.id, sent_count)


async def send_message(
    client: httpx.AsyncClient,
    base_url: str,
    chat_id: int,
    text_value: str,
    parse_mode: str | None = None,
) -> bool:
    payload = {
        "chat_id": chat_id,
        "text": text_value,
        "disable_web_page_preview": True,
    }
    if parse_mode:
        payload["parse_mode"] = parse_mode

    try:
        response = await client.post(f"{base_url}/sendMessage", json=payload)
        raise_for_telegram_status(response, "sendMessage")
        return True
    except httpx.HTTPError:
        logger.exception("Failed to send Telegram message to chat %s", chat_id)
        return False
    except RuntimeError:
        logger.exception("Failed to send Telegram message to chat %s", chat_id)
        return False


def verify_internal_secret(value: str | None) -> None:
    if value != settings.internal_secret:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid bot secret")


def cache_confirmation_request(request: PendingConfirmation) -> None:
    stale_requests = [
        cached_request
        for cached_request in pending_by_token.values()
        if cached_request.user_id == request.user_id or normalize_telegram(cached_request.telegram) == normalize_telegram(request.telegram)
    ]
    for stale_request in stale_requests:
        forget_confirmation_request(stale_request)

    pending_by_telegram[normalize_telegram(request.telegram)] = request
    pending_by_token[request.token] = request


def forget_confirmation_request(request: PendingConfirmation) -> None:
    pending_by_telegram.pop(normalize_telegram(request.telegram), None)
    pending_by_token.pop(request.token, None)


def user_to_confirmation(user: User | None) -> PendingConfirmation | None:
    if not user or not user.telegram_confirmation_token:
        return None
    return PendingConfirmation(
        user_id=user.id,
        telegram=display_telegram(user.telegram),
        token=user.telegram_confirmation_token,
    )


def normalize_telegram(value: str) -> str:
    return display_telegram(value).lower()


def display_telegram(value: str) -> str:
    normalized = value.strip().lstrip("@")
    return f"@{normalized}"


def raise_for_telegram_status(response: httpx.Response, action: str) -> None:
    try:
        response.raise_for_status()
    except httpx.HTTPStatusError as error:
        raise RuntimeError(f"Telegram API {action} failed with HTTP {error.response.status_code}") from None

    try:
        payload = response.json()
    except ValueError:
        return

    if payload.get("ok") is False:
        description = payload.get("description", "unknown Telegram API error")
        raise RuntimeError(f"Telegram API {action} failed: {description}")


if __name__ == "__main__":
    asyncio.run(main())
