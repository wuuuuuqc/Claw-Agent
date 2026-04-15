from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel, Field

from app.application import (
    CreateToolCommand,
    ToolApplicationService,
    ToolHealthCheckSnapshot,
    UpdateToolCommand,
)


router = APIRouter(tags=["tools"])


class CreateToolRequest(BaseModel):
    name: str
    tool_kind: str
    transport: str
    command_or_url: str
    enabled: bool = True
    risk_tags: list[str] = Field(default_factory=list)
    timeout_seconds: int = Field(default=30, ge=1)
    connection_config: dict[str, Any] = Field(default_factory=dict)
    secret_ref: str | None = None
    capability_tags: list[str] = Field(default_factory=list)

    model_config = {"extra": "forbid"}


class UpdateToolRequest(BaseModel):
    name: str | None = None
    tool_kind: str | None = None
    transport: str | None = None
    command_or_url: str | None = None
    risk_tags: list[str] | None = None
    timeout_seconds: int | None = Field(default=None, ge=1)
    connection_config: dict[str, Any] | None = None
    secret_ref: str | None = None
    capability_tags: list[str] | None = None

    model_config = {"extra": "forbid"}


def _get_tool_service(request: Request) -> ToolApplicationService:
    return ToolApplicationService(
        storage=request.app.state.storage,
        health_checker=request.app.state.tool_health_checker,
    )


@router.get("/tools")
def list_tools(request: Request) -> dict[str, Any]:
    tools = _get_tool_service(request).list_tools()
    return {"tools": [_serialize_tool(tool) for tool in tools]}


@router.post("/tools", status_code=status.HTTP_201_CREATED)
def create_tool(request_body: CreateToolRequest, request: Request) -> dict[str, Any]:
    tool = _get_tool_service(request).create_tool(
        CreateToolCommand(
            name=request_body.name,
            tool_kind=request_body.tool_kind,
            transport=request_body.transport,
            command_or_url=request_body.command_or_url,
            enabled=request_body.enabled,
            risk_tags=request_body.risk_tags,
            timeout_seconds=request_body.timeout_seconds,
            connection_config=request_body.connection_config,
            secret_ref=request_body.secret_ref,
            capability_tags=request_body.capability_tags,
        )
    )
    return {"tool": _serialize_tool(tool)}


@router.get("/tools/{tool_id}")
def get_tool(tool_id: str, request: Request) -> dict[str, Any]:
    tool = _get_tool_service(request).get_tool(tool_id)
    return {"tool": _serialize_tool(tool)}


@router.patch("/tools/{tool_id}")
def update_tool(
    tool_id: str,
    request_body: UpdateToolRequest,
    request: Request,
) -> dict[str, Any]:
    tool = _get_tool_service(request).update_tool(
        tool_id,
        UpdateToolCommand(
            name=request_body.name,
            tool_kind=request_body.tool_kind,
            transport=request_body.transport,
            command_or_url=request_body.command_or_url,
            risk_tags=request_body.risk_tags,
            timeout_seconds=request_body.timeout_seconds,
            connection_config=request_body.connection_config,
            secret_ref=request_body.secret_ref,
            capability_tags=request_body.capability_tags,
        ),
    )
    return {"tool": _serialize_tool(tool)}


@router.post("/tools/{tool_id}/enable")
def enable_tool(tool_id: str, request: Request) -> dict[str, Any]:
    tool = _get_tool_service(request).set_enabled(tool_id, enabled=True)
    return {"tool": _serialize_tool(tool)}


@router.post("/tools/{tool_id}/disable")
def disable_tool(tool_id: str, request: Request) -> dict[str, Any]:
    tool = _get_tool_service(request).set_enabled(tool_id, enabled=False)
    return {"tool": _serialize_tool(tool)}


@router.delete("/tools/{tool_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tool(tool_id: str, request: Request) -> Response:
    _get_tool_service(request).delete_tool(tool_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/tools/{tool_id}/health-check")
def health_check_tool(tool_id: str, request: Request) -> dict[str, Any]:
    result = _get_tool_service(request).run_health_check(tool_id)
    return {"health_check": _serialize_health_check(result)}


def _serialize_tool(tool: Any) -> dict[str, Any]:
    return {
        "id": tool.id,
        "name": tool.name,
        "tool_kind": tool.tool_kind,
        "transport": tool.transport,
        "command_or_url": tool.command_or_url,
        "enabled": tool.enabled,
        "risk_tags": tool.risk_tags,
        "timeout_seconds": tool.timeout_seconds,
        "connection_config": tool.connection_config,
        "capability_tags": tool.capability_tags,
        "last_health_status": tool.last_health_status,
        "last_checked_at": _format_datetime(tool.last_checked_at),
        "created_at": _format_datetime(tool.created_at),
        "updated_at": _format_datetime(tool.updated_at),
    }


def _serialize_health_check(result: ToolHealthCheckSnapshot) -> dict[str, Any]:
    return {
        "tool_id": result.tool.id,
        "health_status": result.health_status,
        "checked_at": result.checked_at,
        "message": result.message,
        "tool": _serialize_tool(result.tool),
    }


def _format_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
