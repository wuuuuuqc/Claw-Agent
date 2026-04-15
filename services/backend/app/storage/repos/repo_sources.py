from __future__ import annotations

from sqlalchemy import select

from app.storage.models import RepoSource
from app.storage.repos.base import SqlAlchemyRepository


class RepoSourceRepository(SqlAlchemyRepository[RepoSource]):
    model = RepoSource

    def find_by_workspace_and_url(
        self,
        workspace_id: str,
        canonical_git_url: str,
    ) -> RepoSource | None:
        statement = select(RepoSource).where(
            RepoSource.workspace_id == workspace_id,
            RepoSource.canonical_git_url == canonical_git_url,
        )
        return self.session.scalar(statement)
