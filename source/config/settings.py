import os
from pathlib import Path
from typing import Optional
from urllib.parse import quote_plus

from pydantic import BaseModel, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class RunConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    production: bool = False
    stack_name: str = "main"


class ProjectName(BaseModel):
    title: str = "DeadLock League API"
    path: str = ""
    slug: str = "ddl"


class DbSettings(BaseModel):
    url: str | PostgresDsn | None = None
    test_url: str | PostgresDsn | None = None
    echo: bool = False
    echo_pool: bool = False
    max_overflow: int = 50
    pool_size: int = 10
    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }

    @staticmethod
    def _read_secret_or_env(secret_name: str, env_var_name: str, default: str) -> str:
        run_secret = Path("/run/secrets") / secret_name
        if run_secret.exists() and run_secret.is_file():
            return run_secret.read_text().strip()
        return os.getenv(env_var_name, default)

    @classmethod
    def create_url(cls, db_name: Optional[str] = None) -> str:
        db = db_name or os.getenv("POSTGRES_DB", "ddl")
        user = cls._read_secret_or_env(
            os.getenv("PSQL_USER_SECRET_NAME", ""),
            "POSTGRES_USER",
            "ddl",
        )
        password = cls._read_secret_or_env(
            os.getenv("PSQL_PASSWORD_SECRET_NAME", ""),
            "POSTGRES_PASSWORD",
            "ddl",
        )
        host = os.getenv("POSTGRES_HOST", "localhost")
        port = os.getenv("POSTGRES_PORT", "5432")
        return f"postgresql+asyncpg://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/{db}"

    def __init__(self, **kwargs):
        kwargs.setdefault("url", type(self).create_url())
        kwargs.setdefault("test_url", type(self).create_url("test_database"))
        super().__init__(**kwargs)


class ApiV1Prefix(BaseModel):
    prefix: str = ""


class ApiPrefix(BaseModel):
    prefix: str = ""
    v1: ApiV1Prefix = ApiV1Prefix()


class MiddlewareSettings(BaseModel):
    cors_origins: list[str] = ["http://localhost:5173"]
    allow_methods: list[str] = ["GET", "POST", "PATCH", "DELETE", "OPTIONS"]
    allow_headers: list[str] = ["Authorization", "Content-Type"]


class JWTTokenSettings(BaseModel):
    secret: str = "change-me"
    algorithm: str = "HS256"
    access_expire_minutes: int = 1440
    refresh_expire_days: int = 30


class StorageSettings(BaseModel):
    avatar_storage_dir: Path = Path("uploads/avatars")
    image_storage_dir: Path = Path("uploads/images")
    public_storage_url: str = "http://localhost:8000/uploads"
    max_avatar_size_bytes: int = 4 * 1024 * 1024
    max_image_size_bytes: int = 8 * 1024 * 1024
    allowed_avatar_types: tuple[str, ...] = (
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/gif",
    )
    allowed_image_types: tuple[str, ...] = allowed_avatar_types


class WorkerSettings(BaseModel):
    cache_redis_url: str = "redis://localhost:6379/0"


class TelegramSettings(BaseModel):
    bot_username: str = "ddl_confirmation_bot"
    bot_internal_url: str | None = None
    bot_internal_secret: str = "ddl-dev-internal-secret"


class FrontendSettings(BaseModel):
    public_url: str = "http://localhost:5173"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env.template", ".env"),
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="FASTAPI_CFG__",
        extra="ignore",
    )

    run: RunConfig = RunConfig()
    names: ProjectName = ProjectName()
    db: DbSettings = DbSettings()
    api: ApiPrefix = ApiPrefix()
    middleware: MiddlewareSettings = MiddlewareSettings()
    jwt_token: JWTTokenSettings = JWTTokenSettings()
    storage: StorageSettings = StorageSettings()
    worker: WorkerSettings = WorkerSettings()
    telegram: TelegramSettings = TelegramSettings()
    frontend: FrontendSettings = FrontendSettings()


settings = Settings()
