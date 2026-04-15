from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Request, status
from pydantic import BaseModel

from app.application.repo_sources import (
    CreateRepoSourceCommand,
    RepoSourceApplicationService,
)


router = APIRouter(tags=["repo-sources"])


class CreateRepoSourceRequest(BaseModel):
    workspace_id: str
    git_url: str

    model_config = {"extra": "forbid"}


def _get_repo_source_service(request: Request) -> RepoSourceApplicationService:
    return RepoSourceApplicationService(
        storage=request.app.state.storage,
        public_repo_url_validator=request.app.state.public_repo_url_validator,
    )


@router.post("/repo-sources", status_code=status.HTTP_201_CREATED)
def create_repo_source(
    request_body: CreateRepoSourceRequest,
    request: Request,
) -> dict[str, Any]:
    repo_source = _get_repo_source_service(request).create_repo_source(
        CreateRepoSourceCommand(
            workspace_id=request_body.workspace_id,
            git_url=request_body.git_url,
        )
    )
    return {"repo_source": _serialize_repo_source(repo_source)}


@router.get("/workspaces/{workspace_id}/repo-sources")
def list_repo_sources_for_workspace(
    workspace_id: str,
    request: Request,
) -> dict[str, Any]:
    repo_sources = _get_repo_source_service(request).list_repo_sources_for_workspace(
        workspace_id
    )
    return {"repo_sources": [_serialize_repo_source(repo_source) for repo_source in repo_sources]}


def _serialize_repo_source(repo_source: Any) -> dict[str, Any]:
    return {
        "id": repo_source.id,
        "workspace_id": repo_source.workspace_id,
        "canonical_git_url": repo_source.canonical_git_url,
        "display_git_url": repo_source.display_git_url,
        "default_branch": repo_source.default_branch,
        "last_snapshot_at": _format_datetime(repo_source.last_snapshot_at),
        "last_snapshot_commit": repo_source.last_snapshot_commit,
        "last_snapshot_status": repo_source.last_snapshot_status,
        "created_at": _format_datetime(repo_source.created_at),
        "updated_at": _format_datetime(repo_source.updated_at),
    }


def _format_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
