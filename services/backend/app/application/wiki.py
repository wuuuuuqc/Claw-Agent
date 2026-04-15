from __future__ import annotations

from app.application.errors import ApplicationError
from app.storage import StorageRuntime
from app.storage.models import WikiPage, WikiProposal
from app.storage.repos import WikiPageRepository, WikiProposalRepository, WorkspaceRepository


class WikiPageNotFoundError(ApplicationError):
    status_code = 404
    code = "wiki_page_not_found"


class WikiProposalNotFoundError(ApplicationError):
    status_code = 404
    code = "wiki_proposal_not_found"


class WorkspaceNotFoundError(ApplicationError):
    status_code = 404
    code = "workspace_not_found"


class WikiApplicationService:
    def __init__(self, *, storage: StorageRuntime) -> None:
        self.storage = storage

    def get_wiki_page(self, page_id: str) -> WikiPage:
        session = self.storage.session()
        try:
            page = WikiPageRepository(session).get(page_id)
            if page is None:
                raise WikiPageNotFoundError(
                    "The requested wiki page does not exist.",
                    details={"page_id": page_id},
                )
            return page
        finally:
            session.close()

    def list_wiki_pages_for_workspace(self, workspace_id: str) -> list[WikiPage]:
        session = self.storage.session()
        try:
            workspace = WorkspaceRepository(session).get(workspace_id)
            if workspace is None:
                raise WorkspaceNotFoundError(
                    "The target workspace does not exist.",
                    details={"workspace_id": workspace_id},
                )
            return WikiPageRepository(session).list_by_workspace(workspace_id)
        finally:
            session.close()

    def get_wiki_proposal(self, proposal_id: str) -> WikiProposal:
        session = self.storage.session()
        try:
            proposal = WikiProposalRepository(session).get(proposal_id)
            if proposal is None:
                raise WikiProposalNotFoundError(
                    "The requested wiki proposal does not exist.",
                    details={"proposal_id": proposal_id},
                )
            return proposal
        finally:
            session.close()
