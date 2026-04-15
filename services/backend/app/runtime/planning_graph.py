from __future__ import annotations

from pathlib import Path
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.repo_read import RepoReadService
from app.storage.models import RepoSource
from app.task_types.repo_insight import RepoInsightPlanner


class PlanningState(TypedDict, total=False):
    goal: str
    task_type: str
    input_payload: dict[str, Any]
    repo_source_id: str | None
    repo_source: RepoSource | None
    summary: str
    steps: list[str]
    required_tools: list[str]
    approval_points: list[str]


class TaskPlanningRuntime:
    def __init__(self, *, repo_read_service: RepoReadService) -> None:
        planner_asset = (
            Path(__file__).resolve().parents[1]
            / "instructions"
            / "repo_insight"
            / "planner.md"
        )
        self.repo_insight_planner = RepoInsightPlanner(
            repo_read_service=repo_read_service,
            instruction_asset_path=planner_asset,
        )
        graph = StateGraph(PlanningState)
        graph.add_node("draft_plan", self._draft_plan)
        graph.add_edge(START, "draft_plan")
        graph.add_edge("draft_plan", END)
        self._graph = graph.compile()

    def draft_plan(
        self,
        *,
        task_type: str,
        goal: str,
        input_payload: dict[str, Any],
        repo_source_id: str | None,
        repo_source: RepoSource | None = None,
    ) -> dict[str, object]:
        state = self._graph.invoke(
            {
                "goal": goal,
                "task_type": task_type,
                "input_payload": input_payload,
                "repo_source_id": repo_source_id,
                "repo_source": repo_source,
            },
        )
        return {
            "summary": state["summary"],
            "steps": state["steps"],
            "required_tools": state["required_tools"],
            "approval_points": state["approval_points"],
        }

    def _draft_plan(self, state: PlanningState) -> PlanningState:
        task_type = state["task_type"]
        if task_type == "repo_insight":
            if not state.get("repo_source_id"):
                raise ValueError("repo_insight planning requires repo_source_id.")
            draft = self.repo_insight_planner.draft_plan(
                goal=state["goal"],
                repo_source_id=state["repo_source_id"],
                input_payload=state.get("input_payload", {}),
                repo_source=state.get("repo_source"),
            )
            return draft.model_dump()

        return {
            "summary": (
                "Gather the relevant workspace context, query the configured RAG tool, "
                "and prepare a structured answer."
            ),
            "steps": [
                "Review the question and the available workspace context.",
                "Query the configured RAG MCP tool for supporting material.",
                "Draft a concise structured answer with references.",
                "Decide whether the answer is valuable enough for a later wiki proposal.",
            ],
            "required_tools": ["rag_mcp"],
            "approval_points": ["plan_confirmation"],
        }
