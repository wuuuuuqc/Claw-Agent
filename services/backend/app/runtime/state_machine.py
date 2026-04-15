from __future__ import annotations

from app.storage.models import Task
from app.storage.models.base import utc_now


class InvalidTaskTransitionError(RuntimeError):
    pass


class TaskStateMachine:
    def start_planning(self, task: Task) -> None:
        self._transition(task, from_statuses={"pending"}, to_status="planning")

    def await_plan_confirmation(
        self,
        task: Task,
        *,
        plan_id: str,
        approval_id: str,
    ) -> None:
        self._transition(
            task,
            from_statuses={"planning"},
            to_status="awaiting_plan_confirmation",
        )
        task.plan_id = plan_id
        task.blocking_approval_id = approval_id

    def approve_plan(self, task: Task) -> None:
        self._transition(
            task,
            from_statuses={"awaiting_plan_confirmation"},
            to_status="executing",
        )
        task.blocking_approval_id = None

    def reject_plan(self, task: Task) -> None:
        self._transition(
            task,
            from_statuses={"awaiting_plan_confirmation"},
            to_status="cancelled",
        )
        task.blocking_approval_id = None

    def complete_task(self, task: Task, *, result_id: str) -> None:
        self._transition(
            task,
            from_statuses={"executing"},
            to_status="completed",
        )
        task.result_id = result_id
        task.completed_at = utc_now()

    def fail_task(self, task: Task) -> None:
        self._transition(
            task,
            from_statuses={"executing"},
            to_status="failed",
        )
        task.failed_at = utc_now()

    def await_wiki_confirmation(self, task: Task, *, approval_id: str) -> None:
        self._transition(
            task,
            from_statuses={"executing"},
            to_status="awaiting_wiki_confirmation",
        )
        task.blocking_approval_id = approval_id

    def complete_after_wiki(self, task: Task) -> None:
        self._transition(
            task,
            from_statuses={"awaiting_wiki_confirmation"},
            to_status="completed",
        )
        task.blocking_approval_id = None
        task.completed_at = utc_now()

    def _transition(
        self,
        task: Task,
        *,
        from_statuses: set[str],
        to_status: str,
    ) -> None:
        if task.status not in from_statuses:
            raise InvalidTaskTransitionError(
                f"Cannot transition task from {task.status!r} to {to_status!r}.",
            )

        task.status = to_status
