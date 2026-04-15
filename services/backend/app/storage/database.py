from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import Settings, get_settings
from app.storage.models import Base


@dataclass
class StorageRuntime:
    """Owns the SQLAlchemy engine and session factory for the backend."""

    engine: object
    session_factory: sessionmaker[Session]

    def create_schema(self) -> None:
        Base.metadata.create_all(bind=self.engine)

    def drop_schema(self) -> None:
        Base.metadata.drop_all(bind=self.engine)

    def session(self) -> Session:
        return self.session_factory()

    def dispose(self) -> None:
        self.engine.dispose()


def create_storage_runtime(
    settings: Settings | None = None,
    *,
    database_url: str | None = None,
) -> StorageRuntime:
    resolved_settings = settings or get_settings()
    resolved_database_url = database_url or resolved_settings.database_url

    engine_kwargs: dict[str, object] = {
        "echo": resolved_settings.storage_echo,
    }

    if resolved_database_url.startswith("sqlite"):
        engine_kwargs["connect_args"] = {"check_same_thread": False}

    if resolved_database_url.endswith(":memory:"):
        engine_kwargs["poolclass"] = StaticPool

    engine = create_engine(resolved_database_url, **engine_kwargs)
    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )
    return StorageRuntime(engine=engine, session_factory=session_factory)
