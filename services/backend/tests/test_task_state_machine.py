from __future__ import annotations

import pytest

from app.runtime.state_machine import InvalidTaskTransitionError, TaskStateMachine
from app.storage.models import Task


def make_task(*, status: str = "pending") -> Task:
    return Task(
        workspace_id="ws_001",
        task_type="repo_insight",
        goal="Explain the project structure.",
        status=status,
        input_payload={"git_url": "https://github.com/example/project"},
    )


def test_state_machine_advances_into_plan_confirmation() -> None:
    task = make_task(status="pending")
    state_machine = TaskStateMachine()

    state_machine.start_planning(task)
    state_machine.await_plan_confirmation(
        task,
        plan_id="plan_001",
        approval_id="approval_001",
    )

    assert task.status == "awaiting_plan_confirmation"
    assert task.plan_id == "plan_001"
    assert task.blocking_approval_id == "approval_001"


def test_state_machine_rejects_plan_into_cancelled() -> None:
    task = make_task(status="awaiting_plan_confirmation")
    task.blocking_approval_id = "approval_001"
    state_machine = TaskStateMachine()

    state_machine.reject_plan(task)

    assert task.status == "cancelled"
    assert task.blocking_approval_id is None


def test_state_machine_blocks_invalid_transition() -> None:
    task = make_task(status="pending")
    state_machine = TaskStateMachine()

    with pytest.raises(InvalidTaskTransitionError):
        state_machine.reject_plan(task)
