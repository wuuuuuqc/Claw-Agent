from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.application.task_results import TaskResultApplicationService
from app.bootstrap import create_api_app
from app.config import Settings
from app.knowledge import WikiKnowledgeService
from app.repo_read import RepoReadService
from app.repo_read.models import RepoDirectoryEntry, RepoFileContent, RepoSnapshot
from app.repo_read.provider import RepoReadProvider
from app.repo_sources.validation import (
    HttpPublicRepoUrlValidator,
    RepoSourceNotPublicError,
)
from app.runtime import TaskExecutionRuntime, TaskPlanningRuntime
from app.storage import StorageRuntime, create_storage_runtime


class FakePublicRepoUrlValidator(HttpPublicRepoUrlValidator):
    def _assert_publicly_accessible(self, display_git_url: str) -> None:
        lowered = display_git_url.lower()
        if "private" in lowered:
            raise RepoSourceNotPublicError(
                "The repository is not publicly accessible.",
                details={"git_url": display_git_url},
            )


class FakeRepoReadProvider(RepoReadProvider):
    provider_name = "fake"

    def __init__(self) -> None:
        self._snapshots: dict[str, RepoSnapshot] = {}

    def supports(self, repo_source) -> bool:
        return repo_source.canonical_git_url.startswith("https://github.com/")

    def snapshot(self, repo_source) -> RepoSnapshot:
        snapshot = RepoSnapshot(
            repo_source_id=repo_source.id,
            provider=self.provider_name,
            default_branch="main",
            commit_sha="abc123def456",
            tree_entries_count=4,
        )
        self._snapshots[repo_source.id] = snapshot
        return snapshot

    def list_directory(self, repo_source, path: str) -> list[RepoDirectoryEntry]:
        if path:
            return []
        return [
            RepoDirectoryEntry(path="src", entry_type="directory"),
            RepoDirectoryEntry(path="tests", entry_type="directory"),
            RepoDirectoryEntry(path="README.md", entry_type="file", size_bytes=1024),
            RepoDirectoryEntry(path="pyproject.toml", entry_type="file", size_bytes=256),
        ]

    def read_file(self, repo_source, path: str) -> RepoFileContent:
        return RepoFileContent(
            path=path,
            content="# Example repo\n",
            encoding="utf-8",
            size_bytes=15,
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
    app.state.repo_read_service = RepoReadService(
        storage=storage,
        providers=[FakeRepoReadProvider()],
    )
    app.state.task_planning_runtime = TaskPlanningRuntime(
        repo_read_service=app.state.repo_read_service,
    )
    app.state.task_execution_runtime = TaskExecutionRuntime(
        repo_read_service=app.state.repo_read_service,
    )
    app.state.task_result_service = TaskResultApplicationService(
        storage=storage,
        execution_runtime=app.state.task_execution_runtime,
        state_machine=app.state.task_state_machine,
        event_service=app.state.task_event_service,
        knowledge_service=WikiKnowledgeService(),
    )
    return app


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
