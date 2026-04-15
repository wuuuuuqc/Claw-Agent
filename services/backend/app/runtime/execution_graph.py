from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.repo_read import RepoReadService
from app.storage.models import Task, TaskPlan
from app.task_types.repo_insight import RepoInsightExecutor


class ExecutionState(TypedDict, total=False):
    task: Task
    current_plan: TaskPlan
    summary: str
    result_payload: dict[str, Any]
    rendered_markdown: str
    tool_traces: list[dict[str, Any]]


class TaskExecutionRuntime:
    def __init__(self, *, repo_read_service: RepoReadService) -> None:
        self.repo_insight_executor = RepoInsightExecutor(
            repo_read_service=repo_read_service,
        )
        graph = StateGraph(ExecutionState)
        graph.add_node("execute_task", self._execute_task)
        graph.add_edge(START, "execute_task")
        graph.add_edge("execute_task", END)
        self._graph = graph.compile()

    def execute_task(
        self,
        *,
        task: Task,
        current_plan: TaskPlan,
    ) -> dict[str, Any]:
        state = self._graph.invoke(
            {
                "task": task,
                "current_plan": current_plan,
            }
        )
        return {
            "summary": state["summary"],
            "result_payload": state["result_payload"],
            "rendered_markdown": state["rendered_markdown"],
            "tool_traces": state["tool_traces"],
        }

    def _execute_task(self, state: ExecutionState) -> ExecutionState:
        task = state["task"]
        if task.task_type == "repo_insight":
            if task.repo_source_id is None:
                raise ValueError("repo_insight execution requires repo_source_id.")
            result = self.repo_insight_executor.execute(
                goal=task.goal,
                repo_source_id=task.repo_source_id,
                input_payload=task.input_payload,
            )
            return result.model_dump()

        raise ValueError(f"Unsupported task type for execution: {task.task_type}")
