from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph


class PlanningState(TypedDict, total=False):
    goal: str
    task_type: str
    input_payload: dict[str, Any]
    repo_source_id: str | None
    summary: str
    steps: list[str]
    required_tools: list[str]
    approval_points: list[str]


class TaskPlanningRuntime:
    def __init__(self) -> None:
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
    ) -> dict[str, object]:
        state = self._graph.invoke(
            {
                "goal": goal,
                "task_type": task_type,
                "input_payload": input_payload,
                "repo_source_id": repo_source_id,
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
            repo_reference = state.get("repo_source_id") or "a new repository source"
            return {
                "summary": (
                    "Normalize the repository source, inspect the project structure, "
                    "and prepare wiki-ready findings."
                ),
                "steps": [
                    f"Load {repo_reference} into the planning context.",
                    "Inspect the repository structure and key entry points.",
                    "Summarize module boundaries and important flows.",
                    "Prepare findings that can later be proposed to the workspace wiki.",
                ],
                "required_tools": ["repo_read"],
                "approval_points": ["plan_confirmation"],
            }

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
