# DeadLock League Backend

FastAPI backend for `DDL-front`, built with the same project shape used in `calorie_io`: `source/` app package, Pydantic Settings, async SQLAlchemy, Alembic, and versioned view modules.

## Run

```bash
poetry install
cp .env.template .env
poetry run alembic upgrade head
poetry run uvicorn source.main:create_app --factory --reload --host 0.0.0.0 --port 8000
```

Docker:

```bash
docker compose up -d --build
docker compose exec backend alembic upgrade head
```

`frontend` in this compose file is optional to avoid port conflicts with the standalone `DDL-front` compose project. Start it only when needed:

```bash
docker compose --profile frontend up -d --build frontend
```

Telegram confirmation link generation needs the public bot username:

```env
FASTAPI_CFG__TELEGRAM__BOT_USERNAME=your_bot_username
FASTAPI_CFG__FRONTEND__PUBLIC_URL=http://localhost:5173
BOT_TOKEN=your_botfather_token
```

The Telegram bot runs as the `telegram-bot` service in this compose project. It is a separate process inside the backend codebase and uses Pydantic models plus Pydantic Settings with `BOT_` variables:

```env
BOT_TOKEN=your_botfather_token
BOT_DATABASE_URL=postgresql+asyncpg://ddl:ddl@postgres:5432/ddl
BOT_BACKEND_INTERNAL_URL=http://backend:8000
BOT_INTERNAL_SECRET=ddl-dev-internal-secret
```

The default compose file sets the internal URLs for Docker. For local host execution, run:

```bash
poetry run python -m source.telegram_bot.main
```

and use host URLs in `.env`, for example:

```env
BOT_DATABASE_URL=postgresql+asyncpg://ddl:ddl@localhost:5432/ddl
BOT_BACKEND_INTERNAL_URL=http://localhost:8000
```

Create or promote an admin from Docker:

```bash
docker compose exec backend python -m source.scripts.create_admin --username admin --telegram @admin_tg --password admin-password
```

The script marks Telegram as confirmed by default so the account can open `/admin` immediately.

Frontend default API URL:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Main Endpoints

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `GET /auth/me`
- `GET /auth/telegram-confirmation`
- `POST /auth/logout`
- `GET /home`
- `GET /news`
- `GET /news/{slug}`
- `GET /tournaments`
- `GET /tournaments/{slug}`
- `POST /tournaments/{slug}/applications`
- `GET /profile`
- `PATCH /users/me`
- `POST /users/me/avatar`
- `GET /users/search`
- `POST /teams`
- `PATCH /teams/{team_id}`
- `POST /teams/{team_id}/invites`
- `POST /teams/invites/{invite_id}/accept`
- `POST /teams/invites/{invite_id}/decline`
- `DELETE /teams/{team_id}/members/{user_id}`
- `GET /notifications`
- `GET /notifications/unread-count`
- `POST /notifications/{notification_id}/read`
- `WS /ws/notifications`
