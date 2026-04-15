from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Minimal runtime settings for the backend skeleton."""

    app_name: str = os.getenv("CLAW_APP_NAME", "Claw Agent Backend")
    app_env: str = os.getenv("CLAW_APP_ENV", "development")
    app_version: str = "0.1.0"
    worker_name: str = os.getenv("CLAW_WORKER_NAME", "claw-backend-worker")


def get_settings() -> Settings:
    return Settings()

