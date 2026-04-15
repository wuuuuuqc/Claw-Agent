from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


def _default_database_url() -> str:
    backend_root = Path(__file__).resolve().parents[1]
    database_path = backend_root / "claw_agent.db"
    return f"sqlite+pysqlite:///{database_path.as_posix()}"


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Minimal runtime settings for the backend skeleton."""

    app_name: str = os.getenv("CLAW_APP_NAME", "Claw Agent Backend")
    app_env: str = os.getenv("CLAW_APP_ENV", "development")
    app_version: str = "0.1.0"
    worker_name: str = os.getenv("CLAW_WORKER_NAME", "claw-backend-worker")
    database_url: str = os.getenv("CLAW_DATABASE_URL", _default_database_url())
    storage_echo: bool = _as_bool(os.getenv("CLAW_STORAGE_ECHO"), default=False)


def get_settings() -> Settings:
    return Settings()
