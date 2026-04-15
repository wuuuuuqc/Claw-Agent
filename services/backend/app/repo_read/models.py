from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RepoSnapshot:
    repo_source_id: str
    provider: str
    default_branch: str
    commit_sha: str
    tree_entries_count: int


@dataclass(frozen=True)
class RepoDirectoryEntry:
    path: str
    entry_type: str
    size_bytes: int | None = None


@dataclass(frozen=True)
class RepoFileContent:
    path: str
    content: str
    encoding: str
    size_bytes: int
