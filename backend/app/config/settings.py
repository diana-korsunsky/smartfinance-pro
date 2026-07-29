from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import timedelta
from functools import lru_cache

from dotenv import find_dotenv, load_dotenv


def _load_environment() -> None:
    env_file = find_dotenv(usecwd=True)
    if env_file:
        load_dotenv(env_file)


def _required(name: str) -> str:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _optional(name: str) -> str | None:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return None
    return value


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv(value: str | None, default: list[str] | None = None) -> list[str]:
    if value is None or value.strip() == "":
        return default or []
    return [item.strip() for item in value.split(",") if item.strip()]


def _parse_int(value: str | None, default: int) -> int:
    if value is None or value.strip() == "":
        return default
    return int(value)


@dataclass(frozen=True)
class AppSettings:
    """Application settings loaded from environment variables."""

    app_env: str
    debug: bool
    secret_key: str
    jwt_secret_key: str
    database_url: str
    cors_origins: list[str]
    gemini_api_key: str | None
    jwt_access_token_minutes: int
    jwt_refresh_token_days: int
    gemini_model: str = "gemini-3.5-flash-lite"
    api_prefix: str = "/api/v1"
    service_name: str = "SmartFinance Pro API"

    @classmethod
    def from_environment(cls) -> "AppSettings":
        _load_environment()
        return cls(
            app_env=os.getenv("APP_ENV", "development"),
            debug=_parse_bool(os.getenv("FLASK_DEBUG"), default=False),
            secret_key=_required("SECRET_KEY"),
            jwt_secret_key=_required("JWT_SECRET_KEY"),
            database_url=_required("DATABASE_URL"),
            cors_origins=_parse_csv(os.getenv("CORS_ORIGINS"), ["http://localhost:5173"]),
            gemini_api_key=_optional("GEMINI_API_KEY"),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            jwt_access_token_minutes=_parse_int(os.getenv("JWT_ACCESS_TOKEN_MINUTES"), 60),
            jwt_refresh_token_days=_parse_int(os.getenv("JWT_REFRESH_TOKEN_DAYS"), 7),
        )

    def to_flask_config(self) -> dict[str, object]:
        return {
            "APP_ENV": self.app_env,
            "DEBUG": self.debug,
            "SECRET_KEY": self.secret_key,
            "JWT_SECRET_KEY": self.jwt_secret_key,
            "JWT_ACCESS_TOKEN_EXPIRES": timedelta(minutes=self.jwt_access_token_minutes),
            "JWT_REFRESH_TOKEN_EXPIRES": timedelta(days=self.jwt_refresh_token_days),
            "JWT_TOKEN_LOCATION": ["headers"],
            "JWT_ERROR_MESSAGE_KEY": "message",
            "SQLALCHEMY_DATABASE_URI": self.database_url,
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
            "SERVICE_NAME": self.service_name,
        }


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    return AppSettings.from_environment()
