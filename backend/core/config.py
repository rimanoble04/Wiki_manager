"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the backend API and worker."""

    database_url: str = "postgresql+asyncpg://wiki:wiki@postgres:5432/wiki"
    redis_url: str = "redis://redis:6379"
    github_token: str = ""
    llm_api_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
