from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.bootstrap import create_api_app
from app.config import Settings
from app.repo_sources.validation import (
    HttpPublicRepoUrlValidator,
    RepoSourceNotPublicError,
)
from app.storage import StorageRuntime, create_storage_runtime


class FakePublicRepoUrlValidator(HttpPublicRepoUrlValidator):
    def _assert_publicly_accessible(self, display_git_url: str) -> None:
        lowered = display_git_url.lower()
        if "private" in lowered:
            raise RepoSourceNotPublicError(
                "The repository is not publicly accessible.",
                details={"git_url": display_git_url},
            )


@pytest.fixture
def storage(tmp_path) -> Iterator[StorageRuntime]:
    database_path = tmp_path / "claw_agent_api_test.db"
    settings = Settings(
        database_url=f"sqlite+pysqlite:///{database_path.as_posix()}",
        storage_echo=False,
    )
    runtime = create_storage_runtime(settings)
    runtime.create_schema()
    try:
        yield runtime
    finally:
        runtime.dispose()


@pytest.fixture
def app(storage: StorageRuntime) -> FastAPI:
    settings = Settings(
        database_url="sqlite+pysqlite:///:memory:",
        storage_echo=False,
    )
    app = create_api_app(settings=settings, storage=storage)
    app.state.public_repo_url_validator = FakePublicRepoUrlValidator()
    return app


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
