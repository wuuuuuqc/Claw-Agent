from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.application.errors import ApplicationError
from app.repo_sources.validation import PublicRepoUrlValidator
from app.storage import StorageRuntime
from app.storage.models import RepoSource
from app.storage.repos import RepoSourceRepository, WorkspaceRepository


class WorkspaceNotFoundError(ApplicationError):
    status_code = 404
    code = "workspace_not_found"


class RepoSourceNotFoundError(ApplicationError):
    status_code = 404
    code = "repo_source_not_found"


class RepoSourceWorkspaceMismatchError(ApplicationError):
    status_code = 409
    code = "repo_source_workspace_mismatch"


@dataclass(frozen=True)
class CreateRepoSourceCommand:
    workspace_id: str
    git_url: str


class RepoSourceApplicationService:
    def __init__(
        self,
        *,
        storage: StorageRuntime,
        public_repo_url_validator: PublicRepoUrlValidator,
    ) -> None:
        self.storage = storage
        self.public_repo_url_validator = public_repo_url_validator

    def list_repo_sources_for_workspace(self, workspace_id: str) -> list[RepoSource]:
        session = self.storage.session()
        try:
            self._ensure_workspace_exists(session, workspace_id)
            return RepoSourceRepository(session).list_by_workspace(workspace_id)
        finally:
            session.close()

    def create_repo_source(self, command: CreateRepoSourceCommand) -> RepoSource:
        session = self.storage.session()
        try:
            self._ensure_workspace_exists(session, command.workspace_id)
            repo_source = self._resolve_repo_source(
                session=session,
                workspace_id=command.workspace_id,
                repo_source_id=None,
                git_url=command.git_url,
            )
            if repo_source is None:
                raise ApplicationError("Repo source resolution unexpectedly returned nothing.")
            session.commit()
            return repo_source
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def resolve_repo_source(
        self,
        *,
        workspace_id: str,
        repo_source_id: str | None,
        git_url: str | None,
        session: Session | None = None,
    ) -> RepoSource | None:
        owns_session = session is None
        active_session = session or self.storage.session()

        try:
            self._ensure_workspace_exists(active_session, workspace_id)
            repo_source = self._resolve_repo_source(
                session=active_session,
                workspace_id=workspace_id,
                repo_source_id=repo_source_id,
                git_url=git_url,
            )
            if owns_session:
                active_session.commit()
            return repo_source
        except Exception:
            if owns_session:
                active_session.rollback()
            raise
        finally:
            if owns_session:
                active_session.close()

    def _resolve_repo_source(
        self,
        *,
        session: Session,
        workspace_id: str,
        repo_source_id: str | None,
        git_url: str | None,
    ) -> RepoSource | None:
        repo_source_repo = RepoSourceRepository(session)

        existing_repo_source: RepoSource | None = None
        if repo_source_id is not None:
            existing_repo_source = repo_source_repo.get(repo_source_id)
            if existing_repo_source is None:
                raise RepoSourceNotFoundError(
                    "The referenced repo source does not exist.",
                    details={"repo_source_id": repo_source_id},
                )
            if existing_repo_source.workspace_id != workspace_id:
                raise RepoSourceWorkspaceMismatchError(
                    "The referenced repo source does not belong to the workspace.",
                    details={
                        "repo_source_id": repo_source_id,
                        "workspace_id": workspace_id,
                    },
                )

        if git_url is None:
            return existing_repo_source

        normalized = self.public_repo_url_validator.normalize(git_url)
        matched_repo_source = repo_source_repo.find_by_workspace_and_url(
            workspace_id,
            normalized.canonical_git_url,
        )
        if matched_repo_source is None:
            matched_repo_source = repo_source_repo.add(
                RepoSource(
                    workspace_id=workspace_id,
                    canonical_git_url=normalized.canonical_git_url,
                    display_git_url=normalized.display_git_url,
                    last_snapshot_status="pending",
                )
            )

        if (
            existing_repo_source is not None
            and existing_repo_source.id != matched_repo_source.id
        ):
            raise RepoSourceWorkspaceMismatchError(
                "The supplied repo_source_id does not match the provided git_url.",
                details={
                    "repo_source_id": existing_repo_source.id,
                    "git_url": git_url,
                },
            )

        return matched_repo_source

    def _ensure_workspace_exists(self, session: Session, workspace_id: str) -> None:
        workspace = WorkspaceRepository(session).get(workspace_id)
        if workspace is None:
            raise WorkspaceNotFoundError(
                "The target workspace does not exist.",
                details={"workspace_id": workspace_id},
            )
