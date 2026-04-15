from __future__ import annotations

from dataclasses import dataclass

from app.application.errors import ApplicationError
from app.application.tasks import TaskNotFoundError
from app.events import TaskEventRecord, TaskEventService
from app.runtime import TaskExecutionRuntime, TaskStateMachine
from app.storage import StorageRuntime
from app.storage.models import TaskEvent, TaskResult
from app.storage.repos import TaskPlanRepository, TaskRepository, TaskResultRepository


class TaskExecutionNotReadyError(ApplicationError):
    status_code = 409
    code = "task_execution_not_ready"


@dataclass(frozen=True)
class TaskExecutionRun:
    task_id: str
    result_id: str
    final_status: str


class TaskResultApplicationService:
    def __init__(
        self,
        *,
        storage: StorageRuntime,
        execution_runtime: TaskExecutionRuntime,
        state_machine: TaskStateMachine,
        event_service: TaskEventService,
    ) -> None:
        self.storage = storage
        self.execution_runtime = execution_runtime
        self.state_machine = state_machine
        self.event_service = event_service

    def execute_ready_tasks(self, *, limit: int = 10) -> int:
        session = self.storage.session()
        try:
            task_ids = [
                task.id
                for task in TaskRepository(session).list_by_status(
                    "executing",
                    limit=limit,
                )
            ]
        finally:
            session.close()

        completed = 0
        for task_id in task_ids:
            self.execute_task(task_id)
            completed += 1
        return completed

    def execute_task(self, task_id: str) -> TaskExecutionRun:
        session = self.storage.session()
        try:
            task_repo = TaskRepository(session)
            task_plan_repo = TaskPlanRepository(session)
            result_repo = TaskResultRepository(session)

            task = task_repo.get(task_id)
            if task is None:
                raise TaskNotFoundError(
                    "The requested task does not exist.",
                    details={"task_id": task_id},
                )

            current_plan = task_plan_repo.get_current_for_task(task.id)
            if (
                task.status != "executing"
                or current_plan is None
                or current_plan.status != "confirmed"
            ):
                raise TaskExecutionNotReadyError(
                    "The task is not ready for execution.",
                    details={"task_id": task.id, "task_status": task.status},
                )

            existing_result = result_repo.get_for_task(task.id)
            if existing_result is not None:
                return TaskExecutionRun(
                    task_id=task.id,
                    result_id=existing_result.id,
                    final_status=task.status,
                )

            outcome = self.execution_runtime.execute_task(
                task=task,
                current_plan=current_plan,
            )

            recorded_events: list[TaskEvent] = []
            for index, tool_trace in enumerate(outcome["tool_traces"], start=1):
                correlation_id = f"tool:{task.id}:{index}"
                recorded_events.append(
                    self.event_service.record_event(
                        session=session,
                        record=TaskEventRecord(
                            task_id=task.id,
                            event_type="tool_call_requested",
                            phase="execution",
                            summary="Tool call requested.",
                            payload=tool_trace,
                            correlation_id=correlation_id,
                        ),
                    )
                )
                recorded_events.append(
                    self.event_service.record_event(
                        session=session,
                        record=TaskEventRecord(
                            task_id=task.id,
                            event_type="tool_call_started",
                            phase="execution",
                            summary="Tool call started.",
                            payload=tool_trace,
                            correlation_id=correlation_id,
                        ),
                    )
                )
                recorded_events.append(
                    self.event_service.record_event(
                        session=session,
                        record=TaskEventRecord(
                            task_id=task.id,
                            event_type="tool_call_finished",
                            phase="execution",
                            summary="Tool call finished.",
                            payload={
                                **tool_trace,
                                "status": "succeeded",
                            },
                            correlation_id=correlation_id,
                        ),
                    )
                )

            task_result = result_repo.add(
                TaskResult(
                    task_id=task.id,
                    summary=str(outcome["summary"]),
                    result_payload=dict(outcome["result_payload"]),
                    rendered_markdown=str(outcome["rendered_markdown"]),
                )
            )
            self.state_machine.complete_task(task, result_id=task_result.id)
            recorded_events.append(
                self.event_service.record_event(
                    session=session,
                    record=TaskEventRecord(
                        task_id=task.id,
                        event_type="task_completed",
                        phase="execution",
                        summary="Task completed.",
                        payload={
                            "result_id": task_result.id,
                            "final_status": "completed",
                        },
                        correlation_id=f"task:{task.id}",
                    ),
                )
            )

            session.commit()
            self.event_service.publish_many(recorded_events)
            return TaskExecutionRun(
                task_id=task.id,
                result_id=task_result.id,
                final_status=task.status,
            )
        except (TaskNotFoundError, TaskExecutionNotReadyError):
            session.rollback()
            raise
        except Exception as exc:
            session.rollback()
            self._mark_task_failed(task_id, exc)
            raise
        finally:
            session.close()

    def _mark_task_failed(self, task_id: str, error: Exception) -> None:
        session = self.storage.session()
        try:
            task = TaskRepository(session).get(task_id)
            if task is None or task.status != "executing":
                return

            self.state_machine.fail_task(task)
            failed_event = self.event_service.record_event(
                session=session,
                record=TaskEventRecord(
                    task_id=task.id,
                    event_type="task_failed",
                    phase="execution",
                    summary="Task failed.",
                    payload={
                        "final_status": "failed",
                        "error_type": error.__class__.__name__,
                        "message": str(error),
                    },
                    correlation_id=f"task:{task.id}",
                ),
            )
            session.commit()
            self.event_service.publish_many([failed_event])
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
