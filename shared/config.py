import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env(key: str, default: str | None = None) -> str:
    value = os.getenv(key, default)
    if value is None:
        raise RuntimeError(f"Missing required environment variable: {key}")
    return value


def env_bool(key: str, default: bool = False) -> bool:
    raw = os.getenv(key)
    if raw is None:
        return default
    return raw.lower() in {"1", "true", "yes", "on"}


def database_config(db_name: str | None = None) -> dict:
    name = db_name or env("DATABASE_NAME")
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": name,
        "USER": os.getenv("POSTGRES_USER", "secret_santa"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", "secret_santa"),
        "HOST": os.getenv("POSTGRES_HOST", "localhost"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
    }


def jwt_settings() -> dict:
    return {
        "ACCESS_TOKEN_LIFETIME_MINUTES": int(os.getenv("JWT_ACCESS_MINUTES", "30")),
        "REFRESH_TOKEN_LIFETIME_DAYS": int(os.getenv("JWT_REFRESH_DAYS", "7")),
        "ALGORITHM": "HS256",
        "SIGNING_KEY": env("JWT_SECRET_KEY", "dev-secret-key-change-me"),
    }


SERVICE_INTERNAL_TOKEN = os.getenv("SERVICE_INTERNAL_TOKEN", "internal-service-secret-token")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
OTP_CHEAT_CODE = os.getenv("OTP_CHEAT_CODE", "000000")
OTP_TTL_SECONDS = int(os.getenv("OTP_TTL_SECONDS", "300"))

USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:8001")
WISHLIST_SERVICE_URL = os.getenv("WISHLIST_SERVICE_URL", "http://localhost:8002")
EVENTS_SERVICE_URL = os.getenv("EVENTS_SERVICE_URL", "http://localhost:8003")
CHAT_SERVICE_URL = os.getenv("CHAT_SERVICE_URL", "http://localhost:8004")
