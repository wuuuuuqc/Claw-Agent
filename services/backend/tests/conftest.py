from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.bootstrap import create_api_app
from app.config import Settings
from app.storage import StorageRuntime, create_storage_runtime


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
    return create_api_app(settings=settings, storage=storage)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
