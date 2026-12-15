from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Every secret comes from the environment (.env locally). Nothing secret is written in code."""
    model_config = SettingsConfigDict(env_file=(ROOT / ".env", ".env"), extra="ignore")

    database_url: str = "postgresql+psycopg://screening:screening@localhost:5432/screening"
    secret_key: str  # required: openssl rand -hex 32
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    models_dir: Path = ROOT / "ml" / "models"
    cors_origins: list[str] = ["http://localhost:5173"]
    first_admin_email: str | None = None
    first_admin_password: str | None = None
    sentry_dsn: str | None = None
    environment: str = "development"


settings = Settings()
