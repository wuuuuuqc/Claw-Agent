from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Request, status
from pydantic import BaseModel, Field

from app.application import CreateTaskCommand, TaskApplicationService, TaskSnapshot
from app.application.repo_sources import RepoSourceApplicationService


router = APIRouter(tags=["tasks"])


class CreateTaskRequest(BaseModel):
    workspace_id: str
    goal: str
    task_type: str | None = None
    input_payload: dict[str, Any] = Field(default_factory=dict)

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


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(request_body: CreateTaskRequest, request: Request) -> dict[str, Any]:
    service = _get_task_service(request)
    result = service.create_task(
        CreateTaskCommand(
            workspace_id=request_body.workspace_id,
            goal=request_body.goal,
            task_type=request_body.task_type,
            input_payload=request_body.input_payload,
        )
    )
    return {
        "task": _serialize_task(result.snapshot.task),
        "accepted": result.accepted,
        "next_step": result.next_step,
    }


@router.get("/tasks/{task_id}")
def get_task(task_id: str, request: Request) -> dict[str, Any]:
    service = _get_task_service(request)
    snapshot = service.get_task_snapshot(task_id)
    return _serialize_task_snapshot(snapshot)


@router.post("/tasks/{task_id}/plan/regenerate")
def regenerate_task_plan(task_id: str, request: Request) -> dict[str, Any]:
    service = _get_task_service(request)
    snapshot = service.regenerate_plan(task_id)
    return _serialize_task_snapshot(snapshot)


@router.get("/workspaces/{workspace_id}/tasks")
def list_tasks_for_workspace(workspace_id: str, request: Request) -> dict[str, Any]:
    service = _get_task_service(request)
    tasks = service.list_tasks_for_workspace(workspace_id)
    return {
        "tasks": [_serialize_task(task) for task in tasks],
    }


def _serialize_task_snapshot(snapshot: TaskSnapshot) -> dict[str, Any]:
    return {
        "task": _serialize_task(snapshot.task),
        "current_plan": _serialize_plan(snapshot.current_plan),
        "blocking_approval": _serialize_approval(snapshot.blocking_approval),
        "latest_result": _serialize_result(snapshot.latest_result),
        "latest_wiki_proposal": _serialize_wiki_proposal(snapshot.latest_wiki_proposal),
    }


def _serialize_task(task: Any) -> dict[str, Any]:
    return {
        "id": task.id,
        "workspace_id": task.workspace_id,
        "task_type": task.task_type,
        "goal": task.goal,
        "status": task.status,
        "repo_source_id": task.repo_source_id,
        "blocking_approval_id": task.blocking_approval_id,
        "created_at": _format_datetime(task.created_at),
        "updated_at": _format_datetime(task.updated_at),
    }


def _serialize_plan(plan: Any | None) -> dict[str, Any] | None:
    if plan is None:
        return None
    return {
        "id": plan.id,
        "version": plan.version,
        "status": plan.status,
        "summary": plan.summary,
        "steps": plan.steps,
        "required_tools": plan.required_tools,
        "approval_points": plan.approval_points,
        "confirmed_at": _format_datetime(plan.confirmed_at),
    }


def _serialize_approval(approval: Any | None) -> dict[str, Any] | None:
    if approval is None:
        return None
    return {
        "id": approval.id,
        "approval_kind": approval.approval_kind,
        "status": approval.status,
        "target_type": approval.target_type,
        "target_id": approval.target_id,
        "reason": approval.reason,
        "risk_level": approval.risk_level,
        "snapshot_payload": approval.snapshot_payload,
        "resolved_by": approval.resolved_by,
        "resolution_note": approval.resolution_note,
        "created_at": _format_datetime(approval.created_at),
        "resolved_at": _format_datetime(approval.resolved_at),
    }


def _serialize_result(result: Any | None) -> dict[str, Any] | None:
    if result is None:
        return None
    return {
        "id": result.id,
        "summary": result.summary,
        "result_payload": result.result_payload,
        "rendered_markdown": result.rendered_markdown,
        "created_at": _format_datetime(result.created_at),
    }


def _serialize_wiki_proposal(proposal: Any | None) -> dict[str, Any] | None:
    if proposal is None:
        return None
    return {
        "id": proposal.id,
        "status": proposal.status,
        "change_kind": proposal.change_kind,
        "target_page_id": proposal.target_page_id,
        "preview_summary": proposal.preview_summary,
        "proposed_title": proposal.proposed_title,
        "created_at": _format_datetime(proposal.created_at),
        "resolved_at": _format_datetime(proposal.resolved_at),
    }


def _format_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
