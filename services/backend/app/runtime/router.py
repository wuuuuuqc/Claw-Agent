from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class TaskRoutingError(ValueError):
    def __init__(
        self,
        code: str,
        message: str,
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}


@dataclass(frozen=True)
class RouteDecision:
    task_type: str
    selection_source: str


class TaskRouter:
    supported_task_types = {"repo_insight", "rag_qa"}

    def select_task_type(
        self,
        *,
        goal: str,
        input_payload: dict[str, Any],
        requested_task_type: str | None,
    ) -> RouteDecision:
        inferred_task_type = self._infer_task_type(goal=goal, input_payload=input_payload)

        if requested_task_type is not None:
            if requested_task_type not in self.supported_task_types:
                raise TaskRoutingError(
                    "task_type_unsupported",
                    "The supplied task_type is not supported.",
                    details={"task_type": requested_task_type},
                )

            if inferred_task_type and inferred_task_type != requested_task_type:
                raise TaskRoutingError(
                    "task_type_input_mismatch",
                    "The supplied task_type does not match the input payload.",
                    details={"task_type": requested_task_type},
                )

            return RouteDecision(
                task_type=requested_task_type,
                selection_source="explicit",
            )

        if inferred_task_type is not None:
            return RouteDecision(
                task_type=inferred_task_type,
                selection_source="inferred",
            )

        return RouteDecision(
            task_type="repo_insight",
            selection_source="default",
        )

    def _infer_task_type(
        self,
        *,
        goal: str,
        input_payload: dict[str, Any],
    ) -> str | None:
        if self._has_repo_insight_payload(input_payload):
            return "repo_insight"

        if self._has_rag_qa_payload(input_payload):
            return "rag_qa"

        lowered_goal = goal.lower()
        if "github" in lowered_goal or "repository" in lowered_goal or "repo" in lowered_goal:
            return "repo_insight"

        return None

    def _has_repo_insight_payload(self, input_payload: dict[str, Any]) -> bool:
        return any(
            self._has_non_empty_string(input_payload, key)
            for key in ("git_url", "repo_source_id")
        )

    def _has_rag_qa_payload(self, input_payload: dict[str, Any]) -> bool:
        if self._has_non_empty_string(input_payload, "question"):
            return True

        return any(
            self._has_non_empty_list(input_payload, key)
            for key in ("wiki_page_ids", "repo_source_ids")
        )

    def _has_non_empty_string(
        self,
        input_payload: dict[str, Any],
        key: str,
    ) -> bool:
        value = input_payload.get(key)
        return isinstance(value, str) and bool(value.strip())

    def _has_non_empty_list(
        self,
        input_payload: dict[str, Any],
        key: str,
    ) -> bool:
        value = input_payload.get(key)
        return isinstance(value, list) and len(value) > 0
