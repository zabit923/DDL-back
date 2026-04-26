# Backend Requirements For DeadLock League

## Goal

FastAPI backend for the DeadLock League frontend. The backend is the only data source: no frontend fixture records and no local fake repositories.

Target stack:

- FastAPI
- Pydantic v2
- Pydantic Settings
- PostgreSQL
- Redis
- Alembic migrations
- JWT auth with access and refresh tokens
- Optional WebSocket notifications through Redis pub/sub

Frontend base URL env:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Backend Env

Use `pydantic-settings`.

```env
APP_ENV=local
APP_NAME=deadlock-league-api
API_PREFIX=
FRONTEND_ORIGINS=http://localhost:5173
DATABASE_URL=postgresql+asyncpg://ddl:ddl@localhost:5432/ddl
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=change-me
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=30
AVATAR_STORAGE_DIR=uploads/avatars
PUBLIC_STORAGE_URL=http://localhost:8000/uploads
```

## Common Rules

- JSON fields are camelCase to match the frontend contracts.
- IDs are strings. UUID is recommended in the database.
- Datetimes are ISO 8601 strings with timezone.
- Public endpoints accept `?lang=ru|en`; response may either return already localized fields or include `localized`.
- Authenticated endpoints require `Authorization: Bearer <accessToken>`.
- Error response:

```json
{
  "detail": "Human readable error",
  "code": "optional_machine_code",
  "field": "optionalFieldName"
}
```

Validation errors may use the standard FastAPI/Pydantic 422 shape.

## Roles

```ts
PublicRole = "guest"
AccountRole = "user" | "organizer" | "admin"
```

Frontend behavior only distinguishes `guest` from authenticated users, but backend should keep `organizer` and `admin` for tournament moderation.

## Core DTOs

### UserDTO

```json
{
  "id": "uuid",
  "username": "Aster",
  "email": "aster@example.com",
  "telegram": "@aster",
  "role": "user",
  "avatarUrl": "https://..."
}
```

### TeamDTO

```json
{
  "id": "uuid",
  "name": "Metro Haze",
  "captainId": "uuid",
  "members": [
    {
      "userId": "uuid",
      "username": "Aster",
      "avatarUrl": "https://...",
      "status": "captain"
    }
  ],
  "totalWins": 0,
  "createdAt": "2026-04-25T12:00:00+03:00"
}
```

`TeamMemberStatus = "captain" | "active" | "invited"`

### ProfileDTO

```json
{
  "user": "UserDTO",
  "team": "TeamDTO | null",
  "achievements": ["AchievementDTO"]
}
```

### AchievementDTO

```json
{
  "id": "first-win",
  "title": "First victory",
  "description": "Win your first tournament series.",
  "unlocked": true,
  "unlockedAt": "2026-04-25T12:00:00+03:00"
}
```

Recommended achievement IDs:

- `first-win`
- `ten-wins`
- `captain`

### NewsDTO

```json
{
  "id": "uuid",
  "slug": "registration-window-open",
  "title": "Registration is open",
  "teaser": "Short teaser",
  "body": "Full text",
  "publishedAt": "2026-04-25T12:00:00+03:00",
  "imageUrl": "https://...",
  "localized": {
    "ru": {
      "title": "Регистрация открыта",
      "teaser": "Короткий анонс",
      "body": "Полный текст"
    }
  }
}
```

### TournamentSummaryDTO

```json
{
  "id": "uuid",
  "slug": "neon-vault-open",
  "title": "Neon Vault Open",
  "status": "upcoming",
  "boFormat": "BO3",
  "startsAt": "2026-05-11T19:00:00+03:00",
  "prizePool": "$5,000",
  "imageUrl": "https://...",
  "registeredTeamsCount": 4,
  "maxTeamsCount": 8,
  "description": "Tournament description",
  "localized": {
    "ru": {
      "title": "Neon Vault Open",
      "description": "Описание турнира",
      "prizePool": "$5,000",
      "rules": ["Правило 1"],
      "links": {
        "/tournaments/neon-vault-open#rules": "Регламент"
      },
      "matches": {
        "match_id": "Финал верхней сетки"
      }
    }
  }
}
```

`TournamentStatus = "upcoming" | "live" | "finished"`

`BoFormat = "BO1" | "BO3" | "BO5"`

### TournamentDetailDTO

Extends `TournamentSummaryDTO`:

```json
{
  "links": [{ "label": "Rulebook", "url": "/tournaments/neon-vault-open#rules" }],
  "bracket": ["BracketSlotDTO"],
  "rules": ["Team roster: captain + five members."],
  "streamLinks": [{ "label": "Main Twitch", "url": "https://twitch.tv/..." }],
  "currentMatch": "MatchDTO | null",
  "liveMatches": ["MatchDTO"],
  "completedMatches": ["MatchDTO"],
  "winnerTeam": "Team name",
  "finalScore": "3:2",
  "canApply": true,
  "myApplication": "ApplicationDTO | null"
}
```

### BracketSlotDTO

```json
{
  "slotNo": 3,
  "seed": "A3",
  "state": "empty",
  "teamName": null,
  "applicationId": null,
  "members": [],
  "score": null
}
```

`SlotState = "empty" | "pending_members" | "pending_admin" | "approved" | "live" | "finished"`

### MatchDTO

```json
{
  "id": "uuid",
  "title": "Upper Final",
  "teamA": "Voltaic",
  "teamB": "Night Protocol",
  "score": "2:1",
  "startsAt": "2026-04-25T20:00:00+03:00",
  "status": "live",
  "streamUrl": "https://twitch.tv/..."
}
```

### ApplicationDTO

```json
{
  "id": "uuid",
  "tournamentSlug": "neon-vault-open",
  "slotNo": 3,
  "teamId": "uuid",
  "teamName": "Metro Haze",
  "captainId": "uuid",
  "members": ["Aster", "Vex", "Mira", "Orbit", "Kade", "Nyx"],
  "status": "pending_members",
  "createdAt": "2026-04-25T12:00:00+03:00"
}
```
1
`ApplicationStatus = "draft" | "pending_members" | "pending_admin" | "approved" | "rejected"`

### NotificationDTO

```json
{
  "id": "uuid",
  "recipientId": "uuid",
  "title": "Invitation to Metro Haze",
  "body": "Aster invited you to join Metro Haze.",
  "localized": {
    "ru": {
      "title": "Инвайт в команду Metro Haze",
      "body": "Aster приглашает вас в Metro Haze."
    }
  },
  "href": "/profile",
  "createdAt": "2026-04-25T12:00:00+03:00",
  "read": false
}
```

## API Contracts

### Auth

#### POST `/auth/register`

Request:

```json
{
  "username": "Aster",
  "email": "aster@example.com",
  "password": "strong-password",
  "telegram": "@aster"
}
```

Response:

```json
{
  "accessToken": "jwt",
  "refreshToken": "jwt-or-random-token",
  "tokenType": "bearer",
  "expiresIn": 1800,
  "user": "UserDTO"
}
```

Rules:

- `username` is unique, 3-24 chars, letters/digits/underscore/hyphen.
- `email` is unique and normalized to lowercase.
- `telegram` is optional but must start with `@` if provided.
- password is hashed with Argon2 or bcrypt, never stored raw.

#### POST `/auth/login`

Request:

```json
{
  "email": "aster@example.com",
  "password": "strong-password"
}
```

Response: same as register.

#### POST `/auth/refresh`

Request:

```json
{
  "refreshToken": "token"
}
```

Response: same token fields as register, plus `user`.

#### GET `/auth/me`

Response: `UserDTO`

#### POST `/auth/logout`

Invalidates current refresh token. Response: `204 No Content`.

### Home

#### GET `/home?lang=ru|en`

Response:

```json
{
  "featuredTournament": "TournamentDetailDTO",
  "latestNews": ["NewsDTO"],
  "counters": {
    "tournaments": 3,
    "users": 42,
    "applications": 12
  }
}
```

### News

#### GET `/news?lang=ru|en&limit=20&offset=0`

Response may be an array or paginated object:

```json
{
  "items": ["NewsDTO"],
  "total": 30,
  "limit": 20,
  "offset": 0
}
```

#### GET `/news/{slug}?lang=ru|en`

Response: `NewsDTO`

### Tournaments

#### GET `/tournaments?status=upcoming|live|finished&lang=ru|en`

Response: `TournamentDetailDTO[]` or paginated object.

#### GET `/tournaments/{slug}?lang=ru|en`

Response: `TournamentDetailDTO`

`myApplication` should be included when the user is authenticated and has an application for this tournament.

### Tournament Applications

#### POST `/tournaments/{slug}/applications`

Auth required.

Request:

```json
{
  "slotNo": 3,
  "teamId": "uuid"
}
```

Response: `ApplicationDTO`

Rules:

- User must be a team member.
- Prefer requiring the user to be team captain for submission.
- Team must have exactly 6 members with statuses allowing application.
- Slot must exist and be `empty`.
- Tournament must be `upcoming` and `canApply=true`.
- Create application with `pending_members`.
- Update bracket slot to `pending_members`.
- Notify all team members and organizers.
- When all invited members accept team membership, application may move to `pending_admin`.
- Organizer/admin can approve or reject from admin endpoints.

### Profile

#### GET `/profile`

Auth required. Response: `ProfileDTO`

#### PATCH `/users/me`

Auth required.

Request:

```json
{
  "username": "Aster",
  "email": "aster@example.com",
  "telegram": "@aster",
  "avatarUrl": "https://..."
}
```

Response: `ProfileDTO`

Rules:

- Revalidate unique `username` and `email`.
- `avatarUrl` must be a backend-controlled URL from avatar upload or an allowed external URL if external avatars are permitted.

#### POST `/users/me/avatar`

Auth required. Multipart form upload:

- field: `file`
- allowed: jpg/png/webp/gif
- max size: 4 MB

Response:

```json
{
  "avatarUrl": "http://localhost:8000/uploads/avatars/user-id.webp"
}
```

### Users

#### GET `/users/search?q=ast`

Auth required. Response: `UserDTO[]` or paginated object.

Rules:

- Search by username prefix or trigram.
- Exclude deleted/banned users.
- Limit default 6.

### Teams

#### POST `/teams`

Auth required.

Request:

```json
{
  "name": "Metro Haze"
}
```

Response: `ProfileDTO`

Rules:

- User cannot already be in another active team.
- Creator becomes captain.
- Create `captain` team member row.
- Unlock `captain` achievement when roster reaches 6 members, not immediately.

#### PATCH `/teams/{teamId}`

Auth required, captain only.

Request:

```json
{
  "name": "Metro Haze Prime"
}
```

Response: `ProfileDTO`

#### POST `/teams/{teamId}/invites`

Auth required, captain only.

Request:

```json
{
  "username": "Vex"
}
```

Response: `ProfileDTO`

Rules:

- Team max size: 6.
- Invited user cannot already be in the team.
- Create `team_invites` row.
- Add team member with `invited` status or keep a separate invite row and expose it as `invited`.
- Create notification for invited user.
- Create confirmation notification for captain.

Recommended extra endpoints for invite handling:

- `POST /teams/invites/{inviteId}/accept`
- `POST /teams/invites/{inviteId}/decline`

#### DELETE `/teams/{teamId}/members/{userId}`

Auth required, captain only.

Response: `ProfileDTO`

Rules:

- Captain cannot remove self through this endpoint.
- Removing a member should invalidate pending applications if the roster becomes incomplete.
- Notify removed member.

### Notifications

#### GET `/notifications?lang=ru|en&limit=50&offset=0`

Auth required. Response: `NotificationDTO[]` or paginated object.

#### GET `/notifications/unread-count`

Auth required.

Response:

```json
{
  "count": 3
}
```

#### POST `/notifications/{id}/read`

Auth required. Response: `204 No Content`.

Rules:

- User can only read own notifications.
- Recalculate unread count from DB or cache.

#### WS `/ws/notifications`

Auth with token query or first message:

```text
ws://localhost:8000/ws/notifications?token=<accessToken>
```

Message:

```json
{
  "type": "notification.created",
  "payload": "NotificationDTO"
}
```

Use Redis pub/sub to fan out notifications across workers.

## Database Model Outline

Recommended PostgreSQL tables:

- `users`
  - `id uuid pk`
  - `username citext unique`
  - `email citext unique`
  - `telegram varchar nullable`
  - `password_hash text`
  - `role varchar`
  - `avatar_url text nullable`
  - `created_at timestamptz`
  - `updated_at timestamptz`

- `refresh_tokens`
  - `id uuid pk`
  - `user_id fk users.id`
  - `token_hash text unique`
  - `expires_at timestamptz`
  - `revoked_at timestamptz nullable`
  - `created_at timestamptz`

- `news`
  - `id uuid pk`
  - `slug citext unique`
  - `title text`
  - `teaser text`
  - `body text`
  - `image_url text`
  - `published_at timestamptz`
  - `created_at timestamptz`

- `news_localizations`
  - `id uuid pk`
  - `news_id fk news.id`
  - `language varchar(2)`
  - `title text`
  - `teaser text`
  - `body text`
  - unique `(news_id, language)`

- `tournaments`
  - `id uuid pk`
  - `slug citext unique`
  - `title text`
  - `status varchar`
  - `bo_format varchar`
  - `starts_at timestamptz`
  - `prize_pool text`
  - `image_url text`
  - `max_teams_count int`
  - `description text`
  - `can_apply bool`
  - `winner_team text nullable`
  - `final_score text nullable`

- `tournament_localizations`
  - `id uuid pk`
  - `tournament_id fk tournaments.id`
  - `language varchar(2)`
  - `title text nullable`
  - `description text nullable`
  - `prize_pool text nullable`
  - `rules jsonb nullable`
  - `links jsonb nullable`
  - `matches jsonb nullable`

- `tournament_links`
  - `id uuid pk`
  - `tournament_id fk tournaments.id`
  - `label text`
  - `url text`
  - `kind varchar`
  - `sort_order int`

- `tournament_rules`
  - `id uuid pk`
  - `tournament_id fk tournaments.id`
  - `body text`
  - `sort_order int`

- `teams`
  - `id uuid pk`
  - `name text`
  - `captain_id fk users.id`
  - `total_wins int default 0`
  - `created_at timestamptz`

- `team_members`
  - `team_id fk teams.id`
  - `user_id fk users.id`
  - `status varchar`
  - `created_at timestamptz`
  - primary key `(team_id, user_id)`

- `team_invites`
  - `id uuid pk`
  - `team_id fk teams.id`
  - `invited_user_id fk users.id`
  - `invited_by_user_id fk users.id`
  - `status varchar`
  - `created_at timestamptz`
  - `responded_at timestamptz nullable`

- `applications`
  - `id uuid pk`
  - `tournament_id fk tournaments.id`
  - `team_id fk teams.id`
  - `slot_no int`
  - `status varchar`
  - `created_at timestamptz`
  - unique `(tournament_id, slot_no)`
  - unique `(tournament_id, team_id)`

- `bracket_slots`
  - `id uuid pk`
  - `tournament_id fk tournaments.id`
  - `slot_no int`
  - `seed text`
  - `state varchar`
  - `team_id fk teams.id nullable`
  - `application_id fk applications.id nullable`
  - `score text nullable`
  - unique `(tournament_id, slot_no)`

- `matches`
  - `id uuid pk`
  - `tournament_id fk tournaments.id`
  - `title text`
  - `team_a_id fk teams.id nullable`
  - `team_b_id fk teams.id nullable`
  - `team_a_name text`
  - `team_b_name text`
  - `score text`
  - `starts_at timestamptz`
  - `status varchar`
  - `stream_url text nullable`

- `notifications`
  - `id uuid pk`
  - `recipient_id fk users.id nullable`
  - `title text`
  - `body text`
  - `localized jsonb nullable`
  - `href text`
  - `read_at timestamptz nullable`
  - `created_at timestamptz`

- `achievements`
  - `id text pk`
  - `title text`
  - `description text`

- `user_achievements`
  - `user_id fk users.id`
  - `achievement_id fk achievements.id`
  - `unlocked_at timestamptz`
  - primary key `(user_id, achievement_id)`

## Redis Usage

- JWT refresh token blacklist or session cache if needed.
- Notification unread count cache: `notifications:unread:{user_id}`.
- WebSocket pub/sub channels: `notifications:{user_id}`.
- Rate limits for auth and invite endpoints.

Cache must not be the source of truth. PostgreSQL remains authoritative.

## Business Logic

### Registration And Login

1. Validate request with Pydantic.
2. Normalize email and username.
3. Hash password.
4. Issue access and refresh token.
5. Return `AuthResponseDTO`.

### Team Lifecycle

1. User creates team and becomes captain.
2. Captain invites users by username.
3. Invited user receives notification.
4. Accepted invite changes member status to `active`.
5. Captain can rename team and remove non-captain members.
6. Full roster is captain + five active members.

### Tournament Application

1. Captain chooses empty slot.
2. Backend validates tournament, slot, team membership, roster size.
3. Application is created.
4. Slot becomes `pending_members` or `pending_admin`.
5. Notifications are sent.
6. Organizer/admin approves application.
7. Slot becomes `approved`.

### Achievements

Recommended unlock rules:

- `captain`: user captains a team with 6 members.
- `first-win`: user's team wins first official match or tournament series.
- `ten-wins`: user's team total wins reaches 10.

Achievements should be calculated server-side after match/tournament updates.

## Pydantic Notes

- Use `BaseModel` with `ConfigDict(populate_by_name=True, alias_generator=to_camel)`.
- Validate `telegram` with regex `^@[A-Za-z0-9_]{5,32}$` when present.
- Use enums for statuses.
- Use `EmailStr` for email.
- Return camelCase aliases from all endpoints.

## Security

- CORS only for configured frontend origins.
- Hash passwords with Argon2 or bcrypt.
- Store refresh tokens hashed.
- Rate limit login/register/invite endpoints.
- Verify ownership on every profile/team/notification operation.
- Avatar upload must validate MIME type and size.
- Do not expose password hashes, refresh token hashes, or internal moderation notes.

## Frontend Integration Checklist

- `GET /home` returns a usable featured tournament, at least one latest news item, and counters.
- `GET /news` and `GET /tournaments` support `lang`.
- Auth endpoints return `accessToken`, `refreshToken`, `tokenType`, `expiresIn`, and `user`.
- `/auth/me` works with access token after page reload.
- `/profile` returns user, team, and achievements.
- Avatar upload returns `avatarUrl`.
- Team invite creates notification for invited user.
- Application submit updates bracket state and returns `ApplicationDTO`.
- Notifications unread count updates after `POST /notifications/{id}/read`.
