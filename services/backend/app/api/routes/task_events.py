from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

from app.application import TaskApplicationService
from app.application.repo_sources import RepoSourceApplicationService
from app.events import TaskEventService
from app.storage.models import TaskEvent


router = APIRouter(tags=["task-events"])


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


def _get_event_service(request: Request) -> TaskEventService:
    return request.app.state.task_event_service


@router.get("/tasks/{task_id}/events")
def list_task_events(
    task_id: str,
    request: Request,
    after_sequence_no: int | None = Query(default=None, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
) -> dict[str, Any]:
    _get_task_service(request).get_task_snapshot(task_id)
    events = _get_event_service(request).list_events(
        task_id,
        after_sequence_no=after_sequence_no,
        limit=limit,
    )
    return {
        "events": [_serialize_task_event(event) for event in events],
    }


@router.get("/tasks/{task_id}/events/stream")
def stream_task_events(
    task_id: str,
    request: Request,
    after_sequence_no: int | None = Query(default=None, ge=0),
) -> StreamingResponse:
    _get_task_service(request).get_task_snapshot(task_id)
    event_service = _get_event_service(request)

    def event_stream() -> Any:
        for event in event_service.stream_events(
            task_id,
            after_sequence_no=after_sequence_no,
        ):
            payload = json.dumps(_serialize_task_event(event), ensure_ascii=False)
            yield (
                f"id: {event.sequence_no}\n"
                "event: task_event\n"
                f"data: {payload}\n\n"
            )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


def _serialize_task_event(event: TaskEvent) -> dict[str, Any]:
    return {
        "event_id": event.id,
        "task_id": event.task_id,
        "sequence_no": event.sequence_no,
        "event_type": event.event_type,
        "phase": event.phase,
        "created_at": _format_datetime(event.created_at),
        "summary": event.summary,
        "payload": event.payload,
        "correlation_id": event.correlation_id,
    }


def _format_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
