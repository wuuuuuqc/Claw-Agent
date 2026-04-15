from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.application.errors import ApplicationError
from app.storage import StorageRuntime
from app.storage.models import ToolDefinition
from app.storage.models.base import utc_now
from app.storage.repos import ToolDefinitionRepository
from app.tools import ToolHealthChecker, ToolHealthCheckResult


class ToolNotFoundError(ApplicationError):
    status_code = 404
    code = "tool_not_found"


class ToolPayloadInvalidError(ApplicationError):
    status_code = 400
    code = "tool_payload_invalid"


@dataclass(frozen=True)
class CreateToolCommand:
    name: str
    tool_kind: str
    transport: str
    command_or_url: str
    enabled: bool
    risk_tags: list[str]
    timeout_seconds: int
    connection_config: dict[str, Any]
    secret_ref: str | None
    capability_tags: list[str]


@dataclass(frozen=True)
class UpdateToolCommand:
    name: str | None = None
    tool_kind: str | None = None
    transport: str | None = None
    command_or_url: str | None = None
    risk_tags: list[str] | None = None
    timeout_seconds: int | None = None
    connection_config: dict[str, Any] | None = None
    secret_ref: str | None = None
    capability_tags: list[str] | None = None


@dataclass(frozen=True)
class ToolHealthCheckSnapshot:
    tool: ToolDefinition
    health_status: str
    checked_at: str
    message: str


class ToolApplicationService:
    def __init__(
        self,
        *,
        storage: StorageRuntime,
        health_checker: ToolHealthChecker,
    ) -> None:
        self.storage = storage
        self.health_checker = health_checker

    def list_tools(self) -> list[ToolDefinition]:
        session = self.storage.session()
        try:
            tools = ToolDefinitionRepository(session).list_all()
            return sorted(tools, key=lambda tool: (tool.name.lower(), tool.id))
        finally:
            session.close()

    def get_tool(self, tool_id: str) -> ToolDefinition:
        session = self.storage.session()
        try:
            return self._get_tool_or_raise(session, tool_id)
        finally:
            session.close()

    def create_tool(self, command: CreateToolCommand) -> ToolDefinition:
        session = self.storage.session()
        try:
            repository = ToolDefinitionRepository(session)
            tool = repository.add(
                ToolDefinition(
                    name=self._clean_required_string(command.name, "name"),
                    tool_kind=self._clean_required_string(command.tool_kind, "tool_kind"),
                    transport=self._clean_required_string(command.transport, "transport"),
                    command_or_url=self._clean_required_string(
                        command.command_or_url,
                        "command_or_url",
                    ),
                    enabled=command.enabled,
                    risk_tags=self._clean_string_list(command.risk_tags, "risk_tags"),
                    timeout_seconds=self._clean_timeout(command.timeout_seconds),
                    connection_config=self._clean_dict(
                        command.connection_config,
                        "connection_config",
                    ),
                    secret_ref=self._clean_optional_string(command.secret_ref),
                    capability_tags=self._clean_string_list(
                        command.capability_tags,
                        "capability_tags",
                    ),
                )
            )
            session.commit()
            return tool
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def update_tool(self, tool_id: str, command: UpdateToolCommand) -> ToolDefinition:
        session = self.storage.session()
        try:
            tool = self._get_tool_or_raise(session, tool_id)

            if command.name is not None:
                tool.name = self._clean_required_string(command.name, "name")
            if command.tool_kind is not None:
                tool.tool_kind = self._clean_required_string(
                    command.tool_kind,
                    "tool_kind",
                )
            if command.transport is not None:
                tool.transport = self._clean_required_string(
                    command.transport,
                    "transport",
                )
            if command.command_or_url is not None:
                tool.command_or_url = self._clean_required_string(
                    command.command_or_url,
                    "command_or_url",
                )
            if command.risk_tags is not None:
                tool.risk_tags = self._clean_string_list(command.risk_tags, "risk_tags")
            if command.timeout_seconds is not None:
                tool.timeout_seconds = self._clean_timeout(command.timeout_seconds)
            if command.connection_config is not None:
                tool.connection_config = self._clean_dict(
                    command.connection_config,
                    "connection_config",
                )
            if command.secret_ref is not None:
                tool.secret_ref = self._clean_optional_string(command.secret_ref)
            if command.capability_tags is not None:
                tool.capability_tags = self._clean_string_list(
                    command.capability_tags,
                    "capability_tags",
                )

            session.commit()
            session.refresh(tool)
            return tool
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def set_enabled(self, tool_id: str, *, enabled: bool) -> ToolDefinition:
        session = self.storage.session()
        try:
            tool = self._get_tool_or_raise(session, tool_id)
            tool.enabled = enabled
            session.commit()
            session.refresh(tool)
            return tool
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def delete_tool(self, tool_id: str) -> None:
        session = self.storage.session()
        try:
            tool = self._get_tool_or_raise(session, tool_id)
            session.delete(tool)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def run_health_check(self, tool_id: str) -> ToolHealthCheckSnapshot:
        session = self.storage.session()
        try:
            tool = self._get_tool_or_raise(session, tool_id)
            result = self.health_checker.check(tool)
            checked_at = utc_now()
            tool.last_health_status = result.health_status
            tool.last_checked_at = checked_at
            session.commit()
            session.refresh(tool)
            return ToolHealthCheckSnapshot(
                tool=tool,
                health_status=result.health_status,
                checked_at=checked_at.isoformat().replace("+00:00", "Z"),
                message=result.message,
            )
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def _get_tool_or_raise(self, session: Any, tool_id: str) -> ToolDefinition:
        tool = ToolDefinitionRepository(session).get(tool_id)
        if tool is None:
            raise ToolNotFoundError(
                "The requested tool does not exist.",
                details={"tool_id": tool_id},
            )
        return tool

    def _clean_required_string(self, value: str, field: str) -> str:
        if not isinstance(value, str):
            raise ToolPayloadInvalidError(
                "The request payload contains an invalid field type.",
                details={"field": field},
            )
        cleaned = value.strip()
        if not cleaned:
            raise ToolPayloadInvalidError(
                "The request payload contains an empty required field.",
                details={"field": field},
            )
        return cleaned

    def _clean_optional_string(self, value: str | None) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ToolPayloadInvalidError(
                "The request payload contains an invalid field type.",
                details={"field": "secret_ref"},
            )
        cleaned = value.strip()
        return cleaned or None

    def _clean_string_list(self, values: list[str], field: str) -> list[str]:
        if not isinstance(values, list):
            raise ToolPayloadInvalidError(
                "The request payload contains an invalid field type.",
                details={"field": field},
            )

        cleaned: list[str] = []
        for value in values:
            if not isinstance(value, str):
                raise ToolPayloadInvalidError(
                    "The request payload contains an invalid field type.",
                    details={"field": field},
                )
            stripped = value.strip()
            if stripped:
                cleaned.append(stripped)

        return cleaned

    def _clean_timeout(self, value: int) -> int:
        if not isinstance(value, int):
            raise ToolPayloadInvalidError(
                "The request payload contains an invalid field type.",
                details={"field": "timeout_seconds"},
            )
        if value <= 0:
            raise ToolPayloadInvalidError(
                "timeout_seconds must be a positive integer.",
                details={"field": "timeout_seconds"},
            )
        return value

    def _clean_dict(self, value: dict[str, Any], field: str) -> dict[str, Any]:
        if not isinstance(value, dict):
            raise ToolPayloadInvalidError(
                "The request payload contains an invalid field type.",
                details={"field": field},
            )
        return dict(value)
