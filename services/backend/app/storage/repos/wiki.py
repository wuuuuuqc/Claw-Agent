from __future__ import annotations

from sqlalchemy import select

from app.storage.models import WikiPage, WikiProposal, WikiRevision
from app.storage.repos.base import SqlAlchemyRepository


class WikiPageRepository(SqlAlchemyRepository[WikiPage]):
    model = WikiPage

    def list_by_workspace(self, workspace_id: str) -> list[WikiPage]:
        statement = select(WikiPage).where(WikiPage.workspace_id == workspace_id)
        return list(self.session.scalars(statement))

    def find_by_workspace_and_title(
        self,
        workspace_id: str,
        title: str,
    ) -> WikiPage | None:
        statement = select(WikiPage).where(
            WikiPage.workspace_id == workspace_id,
            WikiPage.title == title,
        )
        return self.session.scalar(statement)


class WikiRevisionRepository(SqlAlchemyRepository[WikiRevision]):
    model = WikiRevision

    def list_for_page(self, page_id: str) -> list[WikiRevision]:
        statement = select(WikiRevision).where(WikiRevision.page_id == page_id)
        return list(self.session.scalars(statement))


class WikiProposalRepository(SqlAlchemyRepository[WikiProposal]):
    model = WikiProposal

    def list_for_task(self, task_id: str) -> list[WikiProposal]:
        statement = select(WikiProposal).where(WikiProposal.task_id == task_id)
        return list(self.session.scalars(statement))
