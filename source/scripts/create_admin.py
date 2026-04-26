import argparse
import asyncio
import os
import re
from datetime import datetime, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError

from source.db import db_helper
from source.db.models.choises.enum import AccountRole
from source.db.models.user import User
from source.services.auth.password import hash_password
from source.services.telegram_confirmation import normalize_telegram_username

USERNAME_RE = re.compile(r"^[A-Za-z0-9_\-а-яА-ЯёЁ]+$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create or promote a DDL admin user.")
    parser.add_argument("--username", required=True, help="Site username, 3-24 chars.")
    parser.add_argument("--telegram", required=True, help="Telegram username, with or without @.")
    parser.add_argument(
        "--password",
        default=os.getenv("DDL_ADMIN_PASSWORD"),
        help="Admin password. Can also be passed through DDL_ADMIN_PASSWORD.",
    )
    parser.add_argument(
        "--unconfirmed",
        action="store_true",
        help="Do not mark Telegram as confirmed. By default admins created by this script are confirmed.",
    )
    return parser.parse_args()


async def create_admin() -> None:
    args = parse_args()
    username = args.username.strip()
    telegram = normalize_telegram_username(args.telegram)
    password = args.password

    if len(username) < 3 or len(username) > 24:
        raise SystemExit("Username must be 3-24 characters.")
    if not USERNAME_RE.fullmatch(username):
        raise SystemExit("Username may contain letters, numbers, hyphen, and underscore.")
    if not password:
        raise SystemExit("Password is required. Use --password or DDL_ADMIN_PASSWORD.")

    async with db_helper.session_factory() as session:
        user = await session.scalar(
            select(User).where(or_(User.username == username, func.lower(User.telegram) == telegram.lower()))
        )

        if user:
            user.username = username
            user.telegram = telegram
            user.password_hash = hash_password(password)
            user.role = AccountRole.admin
            if not args.unconfirmed:
                user.telegram_confirmed_at = user.telegram_confirmed_at or datetime.now(timezone.utc)
                user.telegram_confirmation_token = None
        else:
            user = User(
                username=username,
                telegram=telegram,
                password_hash=hash_password(password),
                role=AccountRole.admin,
                telegram_confirmed_at=None if args.unconfirmed else datetime.now(timezone.utc),
            )
            session.add(user)

        try:
            await session.commit()
        except IntegrityError as error:
            await session.rollback()
            raise SystemExit("Could not create admin: username or Telegram is already used by another account.") from error

        status = "confirmed" if user.telegram_confirmed else "unconfirmed"
        print(f"Admin ready: username={user.username} telegram={user.telegram} status={status}")


def main() -> None:
    asyncio.run(create_admin())


if __name__ == "__main__":
    main()
