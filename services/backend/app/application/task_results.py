from __future__ import annotations

from dataclasses import dataclass

from app.application.errors import ApplicationError
from app.application.tasks import TaskNotFoundError
from app.events import TaskEventRecord, TaskEventService
from app.knowledge import WikiKnowledgeService
from app.runtime import TaskExecutionRuntime, TaskStateMachine
from app.storage import StorageRuntime
from app.storage.models import ApprovalRequest, TaskEvent, TaskResult, WikiProposal
from app.storage.repos import (
    ApprovalRequestRepository,
    RepoSourceRepository,
    TaskPlanRepository,
    TaskRepository,
    TaskResultRepository,
    WikiPageRepository,
    WikiProposalRepository,
)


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
        knowledge_service: WikiKnowledgeService,
    ) -> None:
        self.storage = storage
        self.execution_runtime = execution_runtime
        self.state_machine = state_machine
        self.event_service = event_service
        self.knowledge_service = knowledge_service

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
            approval_repo = ApprovalRequestRepository(session)
            wiki_page_repo = WikiPageRepository(session)
            wiki_proposal_repo = WikiProposalRepository(session)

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
            task.result_id = task_result.id

            wiki_proposal = self._create_wiki_proposal_if_needed(
                task=task,
                task_result=task_result,
                session=session,
                approval_repo=approval_repo,
                wiki_page_repo=wiki_page_repo,
                wiki_proposal_repo=wiki_proposal_repo,
                recorded_events=recorded_events,
            )
            if wiki_proposal is None:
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

    def _create_wiki_proposal_if_needed(
        self,
        *,
        task,
        task_result: TaskResult,
        session,
        approval_repo: ApprovalRequestRepository,
        wiki_page_repo: WikiPageRepository,
        wiki_proposal_repo: WikiProposalRepository,
        recorded_events: list[TaskEvent],
    ) -> WikiProposal | None:
        if not self.knowledge_service.should_suggest_wiki(
            task=task,
            task_result=task_result,
        ):
            return None

        repo_source = (
            RepoSourceRepository(session).get(task.repo_source_id)
            if task.repo_source_id
            else None
        )
        existing_page = wiki_page_repo.find_by_workspace_and_title(
            task.workspace_id,
            self.knowledge_service.build_proposal(
                task=task,
                task_result=task_result,
                existing_page=None,
            ).proposed_title,
        )
        proposal_draft = self.knowledge_service.build_proposal(
            task=task,
            task_result=task_result,
            existing_page=existing_page,
        )
        wiki_proposal = wiki_proposal_repo.add(
            WikiProposal(
                task_id=task.id,
                target_page_id=proposal_draft.target_page_id,
                proposed_title=proposal_draft.proposed_title,
                proposed_content=proposal_draft.proposed_content,
                change_kind=proposal_draft.change_kind,
                status="pending",
                preview_summary=proposal_draft.preview_summary,
            )
        )
        approval_request = approval_repo.add(
            ApprovalRequest(
                task_id=task.id,
                action_type="wiki_apply",
                approval_kind="wiki_apply",
                target_type="wiki_proposal",
                target_id=wiki_proposal.id,
                reason="Apply the generated wiki proposal to the workspace knowledge base.",
                status="pending",
                risk_level="medium",
                snapshot_payload={
                    "proposal_id": wiki_proposal.id,
                    "change_kind": wiki_proposal.change_kind,
                    "proposed_title": wiki_proposal.proposed_title,
                    "target_page_id": wiki_proposal.target_page_id,
                    "repo_source_id": task.repo_source_id,
                    "repo_display_url": repo_source.display_git_url if repo_source else None,
                },
            )
        )
        self.state_machine.await_wiki_confirmation(
            task,
            approval_id=approval_request.id,
        )
        recorded_events.append(
            self.event_service.record_event(
                session=session,
                record=TaskEventRecord(
                    task_id=task.id,
                    event_type="wiki_update_suggested",
                    phase="knowledge",
                    summary="Wiki proposal created.",
                    payload={
                        "proposal_id": wiki_proposal.id,
                        "change_kind": wiki_proposal.change_kind,
                        "proposed_title": wiki_proposal.proposed_title,
                    },
                    correlation_id=f"proposal:{wiki_proposal.id}",
                ),
            )
        )
        recorded_events.append(
            self.event_service.record_event(
                session=session,
                record=TaskEventRecord(
                    task_id=task.id,
                    event_type="approval_requested",
                    phase="approval",
                    summary="Approval requested.",
                    payload={
                        "approval_id": approval_request.id,
                        "approval_kind": approval_request.approval_kind,
                        "target_type": approval_request.target_type,
                        "target_id": approval_request.target_id,
                    },
                    correlation_id=f"approval:{approval_request.id}",
                ),
            )
        )
        return wiki_proposal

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
