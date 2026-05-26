"""Centralised settings (12-factor). All secrets via env."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_ENV: str = "dev"
    SECRET_KEY: str = "change-me"
    DATABASE_URL: str = "postgresql+psycopg://saas:saas@db:5432/saas"
    REDIS_URL: str = "redis://redis:6379/0"
    FRONTEND_URL: str = "http://localhost:3000"
    API_URL: str = "http://localhost:8000"

    # AI
    AI_PROVIDER: str = "openai"
    OPENAI_API_KEY: str = ""

    # Billing
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""

    # JWT
    JWT_ALG: str = "HS256"
    JWT_TTL_MIN: int = 60 * 24


settings = Settings()
