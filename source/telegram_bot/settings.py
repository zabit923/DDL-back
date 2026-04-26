from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env.template", ".env"),
        env_prefix="BOT_",
        extra="ignore",
    )

    token: str = Field(min_length=1)
    database_url: str = "postgresql+asyncpg://ddl:ddl@localhost:5432/ddl"
    poll_interval_seconds: float = 1.0
    backend_internal_url: str = "http://localhost:8000"
    internal_secret: str = "ddl-dev-internal-secret"
    host: str = "0.0.0.0"
    port: int = 8080


settings = BotSettings()
