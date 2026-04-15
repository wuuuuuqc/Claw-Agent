from __future__ import annotations

from dataclasses import dataclass

import pytest

from app.repo_read import RepoMutationNotAllowedError, RepoReadService
from app.repo_read.models import RepoDirectoryEntry, RepoFileContent, RepoSnapshot
from app.repo_read.provider import RepoReadProvider
from app.storage import StorageRuntime
from app.storage.models import RepoSource, Workspace
from app.storage.repos import RepoSourceRepository, WorkspaceRepository


@dataclass
class FakeSnapshotState:
    snapshot: RepoSnapshot
    directories: dict[str, list[RepoDirectoryEntry]]
    files: dict[str, RepoFileContent]


class FakeRepoReadProvider(RepoReadProvider):
    provider_name = "fake"

    def __init__(self) -> None:
        self.states: dict[str, FakeSnapshotState] = {}

    def supports(self, repo_source: RepoSource) -> bool:
        return repo_source.canonical_git_url.startswith("https://github.com/")

    def snapshot(self, repo_source: RepoSource) -> RepoSnapshot:
        state = FakeSnapshotState(
            snapshot=RepoSnapshot(
                repo_source_id=repo_source.id,
                provider=self.provider_name,
                default_branch="main",
                commit_sha="abc123def456",
                tree_entries_count=4,
            ),
            directories={
                "": [
                    RepoDirectoryEntry(path="README.md", entry_type="file", size_bytes=18),
                    RepoDirectoryEntry(path="src", entry_type="directory"),
                    RepoDirectoryEntry(path="pyproject.toml", entry_type="file", size_bytes=32),
                ],
                "src": [
                    RepoDirectoryEntry(path="src/app.py", entry_type="file", size_bytes=22),
                ],
            },
            files={
                "README.md": RepoFileContent(
                    path="README.md",
                    content="# Example project\n",
                    encoding="utf-8",
                    size_bytes=18,
                ),
                "src/app.py": RepoFileContent(
                    path="src/app.py",
                    content="print('hello world')\n",
                    encoding="utf-8",
                    size_bytes=22,
                ),
            },
        )
        self.states[repo_source.id] = state
        return state.snapshot

    def list_directory(self, repo_source: RepoSource, path: str) -> list[RepoDirectoryEntry]:
        return sorted(
            self.states[repo_source.id].directories[path],
            key=lambda entry: (entry.entry_type != "directory", entry.path.lower()),
        )

    def read_file(self, repo_source: RepoSource, path: str) -> RepoFileContent:
        return self.states[repo_source.id].files[path]


def create_repo_source(storage: StorageRuntime) -> RepoSource:
    with storage.session() as session:
        workspace = WorkspaceRepository(session).add(
            Workspace(
                name="Repo Read Lab",
                description="Workspace for repo read tests.",
            )
        )
        repo_source = RepoSourceRepository(session).add(
            RepoSource(
                workspace_id=workspace.id,
                canonical_git_url="https://github.com/example/project.git",
                display_git_url="https://github.com/example/project",
                last_snapshot_status="pending",
            )
        )
        session.commit()
        return repo_source


def test_repo_read_service_snapshots_and_reads_files(storage: StorageRuntime) -> None:
    repo_source = create_repo_source(storage)
    service = RepoReadService(
        storage=storage,
        providers=[FakeRepoReadProvider()],
    )

    snapshot = service.snapshot_repo_source(repo_source.id)
    assert snapshot.default_branch == "main"
    assert snapshot.commit_sha == "abc123def456"

    root_entries = service.list_directory(repo_source.id)
    assert [entry.path for entry in root_entries] == [
        "src",
        "pyproject.toml",
        "README.md",
    ]

    src_entries = service.list_directory(repo_source.id, path="src")
    assert [entry.path for entry in src_entries] == ["src/app.py"]

    readme = service.read_file(repo_source.id, path="README.md")
    assert readme.content.startswith("# Example project")

    with storage.session() as session:
        refreshed = RepoSourceRepository(session).get(repo_source.id)
        assert refreshed is not None
        assert refreshed.default_branch == "main"
        assert refreshed.last_snapshot_commit == "abc123def456"
        assert refreshed.last_snapshot_status == "ready"
        assert refreshed.last_snapshot_at is not None


def test_repo_read_service_rejects_mutation_paths(storage: StorageRuntime) -> None:
    repo_source = create_repo_source(storage)
    service = RepoReadService(
        storage=storage,
        providers=[FakeRepoReadProvider()],
    )

    with pytest.raises(RepoMutationNotAllowedError):
        service.execute_script(repo_source.id, script_path="scripts/bootstrap.sh")

    with pytest.raises(RepoMutationNotAllowedError):
        service.install_dependencies(repo_source.id, manifest_path="package.json")

    with pytest.raises(RepoMutationNotAllowedError):
        service.write_file(repo_source.id, path="README.md", content="mutated")
