from __future__ import annotations

from app.storage.models import RepoSource

from app.repo_read.models import RepoDirectoryEntry, RepoFileContent, RepoSnapshot


class RepoReadProvider:
    provider_name = "provider"

    def supports(self, repo_source: RepoSource) -> bool:
        raise NotImplementedError

    def snapshot(self, repo_source: RepoSource) -> RepoSnapshot:
        raise NotImplementedError

    def list_directory(self, repo_source: RepoSource, path: str) -> list[RepoDirectoryEntry]:
        raise NotImplementedError

    def read_file(self, repo_source: RepoSource, path: str) -> RepoFileContent:
        raise NotImplementedError
