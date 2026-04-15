from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field, field_validator

from app.application.errors import ApplicationError
from app.repo_read import RepoReadService
from app.storage.models import RepoSource


class RepoInsightPlannerInputError(ApplicationError):
    status_code = 400
    code = "repo_insight_input_invalid"


class RepoInsightPlannerInput(BaseModel):
    goal: str
    repo_source_id: str
    focus_scope: list[str] = Field(default_factory=list)

    @field_validator("goal", "repo_source_id")
    @classmethod
    def _ensure_non_empty_string(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("field cannot be empty")
        return cleaned


class RepoInsightPlanDraft(BaseModel):
    summary: str
    steps: list[str]
    required_tools: list[str]
    approval_points: list[str]


class RepoInsightPlanner:
    def __init__(
        self,
        *,
        repo_read_service: RepoReadService,
        instruction_asset_path: Path | None = None,
    ) -> None:
        self.repo_read_service = repo_read_service
        self.instruction_asset_path = instruction_asset_path
        self.output_parser = PydanticOutputParser(pydantic_object=RepoInsightPlanDraft)
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "{instruction_asset}\n\n"
                    "Use the repository snapshot and the user's goal to prepare a "
                    "plan draft that can be shown for confirmation.\n"
                    "{format_instructions}",
                ),
                (
                    "human",
                    "Goal: {goal}\n"
                    "RepoSource: {repo_source_id}\n"
                    "Default branch: {default_branch}\n"
                    "Top-level entries: {root_entries}\n"
                    "Focus scope: {focus_scope}",
                ),
            ]
        )

    def draft_plan(
        self,
        *,
        goal: str,
        repo_source_id: str,
        input_payload: dict[str, Any],
        repo_source: RepoSource | None = None,
    ) -> RepoInsightPlanDraft:
        try:
            planner_input = RepoInsightPlannerInput(
                goal=goal,
                repo_source_id=repo_source_id,
                focus_scope=self._coerce_focus_scope(input_payload.get("focus_scope")),
            )
        except Exception as exc:
            raise RepoInsightPlannerInputError(
                "The repo_insight planner input is invalid.",
                details={"input_payload": input_payload},
            ) from exc

        if repo_source is None:
            snapshot = self.repo_read_service.snapshot_repo_source(planner_input.repo_source_id)
            root_entries = self.repo_read_service.list_directory(planner_input.repo_source_id)
        else:
            snapshot = self.repo_read_service.snapshot_repo_source_record(repo_source)
            root_entries = self.repo_read_service.list_directory_for_repo_source(repo_source)

        formatted_prompt = self.prompt.format_prompt(
            instruction_asset=self._load_instruction_asset(),
            format_instructions=self.output_parser.get_format_instructions(),
            goal=planner_input.goal,
            repo_source_id=planner_input.repo_source_id,
            default_branch=snapshot.default_branch,
            root_entries=", ".join(entry.path for entry in root_entries[:6]) or "(empty)",
            focus_scope=", ".join(planner_input.focus_scope) or "(not specified)",
        )
        _ = formatted_prompt.to_messages()

        plan_json = json.dumps(
            self._build_plan_payload(
                planner_input=planner_input,
                snapshot_default_branch=snapshot.default_branch,
                root_entries=[entry.path for entry in root_entries],
            ),
            ensure_ascii=False,
        )
        return self.output_parser.parse(plan_json)

    def _build_plan_payload(
        self,
        *,
        planner_input: RepoInsightPlannerInput,
        snapshot_default_branch: str,
        root_entries: list[str],
    ) -> dict[str, object]:
        visible_entries = ", ".join(root_entries[:5]) or "the repository root"
        focus_scope = planner_input.focus_scope or [
            "architecture",
            "module_boundaries",
            "entry_points",
        ]
        focus_summary = ", ".join(focus_scope)
        return {
            "summary": (
                f"Inspect the repository snapshot on `{snapshot_default_branch}`, "
                f"focus on {focus_summary}, and prepare wiki-ready technical findings."
            ),
            "steps": [
                (
                    f"Review the `{snapshot_default_branch}` snapshot and map the top-level "
                    f"structure, starting from: {visible_entries}."
                ),
                (
                    f"Inspect the requested focus scope with repo_read: {focus_summary}."
                ),
                "Trace the main module boundaries, entry points, and important internal flows.",
                "Prepare a concise wiki-ready summary with follow-up reading suggestions.",
            ],
            "required_tools": ["repo_read"],
            "approval_points": ["plan_confirmation"],
        }

    def _coerce_focus_scope(self, value: object | None) -> list[str]:
        if value is None:
            return []
        if not isinstance(value, list):
            raise ValueError("focus_scope must be a list")
        normalized: list[str] = []
        for item in value:
            if not isinstance(item, str):
                raise ValueError("focus_scope values must be strings")
            cleaned = item.strip()
            if cleaned:
                normalized.append(cleaned)
        return normalized

    def _load_instruction_asset(self) -> str:
        if self.instruction_asset_path is None:
            return (
                "You are drafting a repo_insight plan for a read-only public repository. "
                "Keep the plan explicit, legible, and safe."
            )
        return self.instruction_asset_path.read_text(encoding="utf-8").strip()
