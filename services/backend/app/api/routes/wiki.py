from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Request

from app.application.wiki import WikiApplicationService


router = APIRouter(tags=["wiki"])


def _get_wiki_service(request: Request) -> WikiApplicationService:
    return WikiApplicationService(storage=request.app.state.storage)


@router.get("/wiki-proposals/{proposal_id}")
def get_wiki_proposal(proposal_id: str, request: Request) -> dict[str, Any]:
    service = _get_wiki_service(request)
    proposal = service.get_wiki_proposal(proposal_id)
    return {
        "wiki_proposal": _serialize_wiki_proposal(proposal, include_content=True),
    }


@router.get("/wiki-pages/{page_id}")
def get_wiki_page(page_id: str, request: Request) -> dict[str, Any]:
    service = _get_wiki_service(request)
    page = service.get_wiki_page(page_id)
    return {
        "wiki_page": _serialize_wiki_page(page),
    }


@router.get("/workspaces/{workspace_id}/wiki-pages")
def list_wiki_pages_for_workspace(
    workspace_id: str,
    request: Request,
) -> dict[str, Any]:
    service = _get_wiki_service(request)
    pages = service.list_wiki_pages_for_workspace(workspace_id)
    return {
        "wiki_pages": [_serialize_wiki_page(page) for page in pages],
    }


def _serialize_wiki_proposal(
    proposal: Any,
    *,
    include_content: bool = False,
) -> dict[str, Any]:
    payload = {
        "id": proposal.id,
        "task_id": proposal.task_id,
        "target_page_id": proposal.target_page_id,
        "proposed_title": proposal.proposed_title,
        "change_kind": proposal.change_kind,
        "status": proposal.status,
        "preview_summary": proposal.preview_summary,
        "created_at": _format_datetime(proposal.created_at),
        "resolved_at": _format_datetime(proposal.resolved_at),
    }
    if include_content:
        payload["proposed_content"] = proposal.proposed_content
    return payload


def _serialize_wiki_page(page: Any) -> dict[str, Any]:
    return {
        "id": page.id,
        "workspace_id": page.workspace_id,
        "title": page.title,
        "content": page.content,
        "source_task_id": page.source_task_id,
        "created_at": _format_datetime(page.created_at),
        "updated_at": _format_datetime(page.updated_at),
    }


def _format_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
