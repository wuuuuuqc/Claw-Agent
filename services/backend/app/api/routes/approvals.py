from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel

from app.application import ApprovalResolutionCommand, TaskApplicationService
from app.application.repo_sources import RepoSourceApplicationService


router = APIRouter(tags=["approvals"])


class ResolveApprovalRequest(BaseModel):
    resolution: Literal["approved", "rejected", "skipped"]
    resolution_note: str | None = None
    resolved_by: str | None = None

    model_config = {"extra": "forbid"}


def _get_task_service(request: Request) -> TaskApplicationService:
    return TaskApplicationService(
        storage=request.app.state.storage,
        router=request.app.state.task_router,
        planning_runtime=request.app.state.task_planning_runtime,
        state_machine=request.app.state.task_state_machine,
        event_service=request.app.state.task_event_service,
        repo_source_service=RepoSourceApplicationService(
            storage=request.app.state.storage,
            public_repo_url_validator=request.app.state.public_repo_url_validator,
        ),
    )


@router.get("/approvals/{approval_id}")
def get_approval(approval_id: str, request: Request) -> dict[str, Any]:
    service = _get_task_service(request)
    approval = service.get_approval(approval_id)
    return {
        "approval": _serialize_approval(approval),
    }


@router.post("/approvals/{approval_id}/resolve")
def resolve_approval(
    approval_id: str,
    request_body: ResolveApprovalRequest,
    request: Request,
) -> dict[str, Any]:
    service = _get_task_service(request)
    result = service.resolve_approval(
        approval_id,
        ApprovalResolutionCommand(
            resolution=request_body.resolution,
            resolution_note=request_body.resolution_note,
            resolved_by=request_body.resolved_by or "user",
        ),
    )
    return {
        "approval": _serialize_approval(result.approval),
        "task_status_after_resolution": result.task_status_after_resolution,
        "next_step": result.next_step,
    }


def _serialize_approval(approval: Any) -> dict[str, Any]:
    return {
        "id": approval.id,
        "approval_kind": approval.approval_kind,
        "status": approval.status,
        "target_type": approval.target_type,
        "target_id": approval.target_id,
        "reason": approval.reason,
        "risk_level": approval.risk_level,
        "resolution_note": approval.resolution_note,
        "resolved_by": approval.resolved_by,
        "created_at": _format_datetime(approval.created_at),
        "resolved_at": _format_datetime(approval.resolved_at),
    }


def _format_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
