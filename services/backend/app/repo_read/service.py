from __future__ import annotations

from app.application.errors import ApplicationError
from app.repo_read.github import RepoReadUnsupportedHostError
from app.repo_read.models import RepoDirectoryEntry, RepoFileContent, RepoSnapshot
from app.repo_read.provider import RepoReadProvider
from app.storage import StorageRuntime
from app.storage.models import RepoSource
from app.storage.models.base import utc_now
from app.storage.repos import RepoSourceRepository


class RepoMutationNotAllowedError(ApplicationError):
    status_code = 409
    code = "repo_mutation_not_allowed"


class RepoReadRepoSourceNotFoundError(ApplicationError):
    status_code = 404
    code = "repo_source_not_found"


class RepoReadService:
    def __init__(
        self,
        *,
        storage: StorageRuntime,
        providers: list[RepoReadProvider],
    ) -> None:
        self.storage = storage
        self.providers = providers

    def snapshot_repo_source(self, repo_source_id: str) -> RepoSnapshot:
        session = self.storage.session()
        try:
            repo_source = self._get_repo_source(session, repo_source_id)
            snapshot = self.snapshot_repo_source_record(repo_source)
            session.commit()
            return snapshot
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def list_directory(
        self,
        repo_source_id: str,
        *,
        path: str = "",
    ) -> list[RepoDirectoryEntry]:
        session = self.storage.session()
        try:
            repo_source = self._get_repo_source(session, repo_source_id)
            entries = self.list_directory_for_repo_source(repo_source, path=path)
            session.commit()
            return entries
        finally:
            session.close()

    def read_file(self, repo_source_id: str, *, path: str) -> RepoFileContent:
        session = self.storage.session()
        try:
            repo_source = self._get_repo_source(session, repo_source_id)
            content = self.read_file_for_repo_source(repo_source, path=path)
            session.commit()
            return content
        finally:
            session.close()

    def snapshot_repo_source_record(self, repo_source: RepoSource) -> RepoSnapshot:
        provider = self._select_provider(repo_source)
        snapshot = provider.snapshot(repo_source)
        repo_source.default_branch = snapshot.default_branch
        repo_source.last_snapshot_commit = snapshot.commit_sha
        repo_source.last_snapshot_at = utc_now()
        repo_source.last_snapshot_status = "ready"
        return snapshot

    def list_directory_for_repo_source(
        self,
        repo_source: RepoSource,
        *,
        path: str = "",
    ) -> list[RepoDirectoryEntry]:
        provider = self._select_provider(repo_source)
        self._ensure_snapshot_ready(repo_source, provider)
        return provider.list_directory(repo_source, path)

    def read_file_for_repo_source(
        self,
        repo_source: RepoSource,
        *,
        path: str,
    ) -> RepoFileContent:
        provider = self._select_provider(repo_source)
        self._ensure_snapshot_ready(repo_source, provider)
        return provider.read_file(repo_source, path)

    def execute_script(self, repo_source_id: str, *, script_path: str) -> None:
        raise RepoMutationNotAllowedError(
            "Executing repository scripts is not allowed in the repo-read layer.",
            details={"repo_source_id": repo_source_id, "script_path": script_path},
        )

    def install_dependencies(self, repo_source_id: str, *, manifest_path: str) -> None:
        raise RepoMutationNotAllowedError(
            "Installing repository dependencies is not allowed in the repo-read layer.",
            details={"repo_source_id": repo_source_id, "manifest_path": manifest_path},
        )

    def write_file(self, repo_source_id: str, *, path: str, content: str) -> None:
        raise RepoMutationNotAllowedError(
            "Writing back into repositories is not allowed in the repo-read layer.",
            details={"repo_source_id": repo_source_id, "path": path},
        )

    def _get_repo_source(self, session, repo_source_id: str) -> RepoSource:
        repo_source = RepoSourceRepository(session).get(repo_source_id)
        if repo_source is None:
            raise RepoReadRepoSourceNotFoundError(
                "The requested repo source does not exist.",
                details={"repo_source_id": repo_source_id},
            )
        return repo_source

    def _ensure_snapshot_ready(
        self,
        repo_source: RepoSource,
        provider: RepoReadProvider,
    ) -> None:
        if repo_source.last_snapshot_status == "ready" and repo_source.last_snapshot_commit:
            return
        snapshot = provider.snapshot(repo_source)
        repo_source.default_branch = snapshot.default_branch
        repo_source.last_snapshot_commit = snapshot.commit_sha
        repo_source.last_snapshot_at = utc_now()
        repo_source.last_snapshot_status = "ready"

    def _select_provider(self, repo_source: RepoSource) -> RepoReadProvider:
        for provider in self.providers:
            if provider.supports(repo_source):
                return provider
        raise RepoReadUnsupportedHostError(
            "No repo-read provider is available for the requested repository host.",
            details={"canonical_git_url": repo_source.canonical_git_url},
        )
