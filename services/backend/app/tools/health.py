from __future__ import annotations

from dataclasses import dataclass

from app.storage.models import ToolDefinition


@dataclass(frozen=True)
class ToolHealthCheckResult:
    health_status: str
    message: str


class ToolHealthChecker:
    def check(self, tool: ToolDefinition) -> ToolHealthCheckResult:
        if not tool.enabled:
            return ToolHealthCheckResult(
                health_status="disabled",
                message="Tool is disabled; health check skipped.",
            )

        target = tool.command_or_url.strip()
        if not target:
            return ToolHealthCheckResult(
                health_status="unhealthy",
                message="Tool target is missing.",
            )

        if tool.transport == "http":
            if not (target.startswith("http://") or target.startswith("https://")):
                return ToolHealthCheckResult(
                    health_status="unhealthy",
                    message="HTTP tools require an http or https URL.",
                )
            return ToolHealthCheckResult(
                health_status="healthy",
                message="HTTP tool definition passed the connectivity skeleton check.",
            )

        if tool.transport in {"in_process", "stdio"}:
            return ToolHealthCheckResult(
                health_status="healthy",
                message="Tool definition passed the connectivity skeleton check.",
            )

        return ToolHealthCheckResult(
            health_status="unhealthy",
            message="Unsupported transport for the current health-check skeleton.",
        )
