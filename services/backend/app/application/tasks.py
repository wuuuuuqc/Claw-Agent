from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from app.application.errors import ApplicationError
from app.application.repo_sources import RepoSourceApplicationService
from app.events import TaskEventRecord, TaskEventService
from app.runtime.planning_graph import TaskPlanningRuntime
from app.runtime.router import TaskRouter, TaskRoutingError
from app.runtime.state_machine import TaskStateMachine
from app.storage import StorageRuntime
from app.storage.models import (
    ApprovalRequest,
    Task,
    TaskEvent,
    TaskPlan,
    TaskResult,
    WikiPage,
    WikiRevision,
)
from app.storage.models.base import utc_now
from app.storage.repos import (
    ApprovalRequestRepository,
    TaskPlanRepository,
    TaskRepository,
    TaskResultRepository,
    WikiPageRepository,
    WikiProposalRepository,
    WikiRevisionRepository,
    WorkspaceRepository,
)


class WorkspaceNotFoundError(ApplicationError):
    status_code = 404
    code = "workspace_not_found"


class TaskNotFoundError(ApplicationError):
    status_code = 404
    code = "task_not_found"


class ApprovalNotFoundError(ApplicationError):
    status_code = 404
    code = "approval_not_found"


class TaskTypeInputMismatchError(ApplicationError):
    status_code = 409
    code = "task_type_input_mismatch"


class InvalidTaskPayloadError(ApplicationError):
    status_code = 400
    code = "task_payload_invalid"


class ApprovalAlreadyResolvedError(ApplicationError):
    status_code = 409
    code = "approval_already_resolved"


class ApprovalResolutionInvalidError(ApplicationError):
    status_code = 409
    code = "approval_resolution_invalid"


class PlanNotConfirmableError(ApplicationError):
    status_code = 409
    code = "plan_not_confirmable"


class PlanRegenerationNotAllowedError(ApplicationError):
    status_code = 409
    code = "plan_regeneration_not_allowed"


@dataclass(frozen=True)
class CreateTaskCommand:
    workspace_id: str
    goal: str
    task_type: str | None
    input_payload: dict[str, Any]


@dataclass(frozen=True)
class ApprovalResolutionCommand:
    resolution: str
    resolution_note: str | None = None
    resolved_by: str = "user"


@dataclass(frozen=True)
class TaskSnapshot:
    task: Task
    current_plan: TaskPlan | None
    blocking_approval: ApprovalRequest | None
    latest_result: TaskResult | None
    latest_wiki_proposal: Any | None


@dataclass(frozen=True)
class CreateTaskResult:
    snapshot: TaskSnapshot
    accepted: bool
    next_step: str


@dataclass(frozen=True)
class ApprovalResolutionResult:
    approval: ApprovalRequest
    task_status_after_resolution: str
    next_step: str


class TaskApplicationService:
    def __init__(
        self,
        *,
        storage: StorageRuntime,
        router: TaskRouter,
        planning_runtime: TaskPlanningRuntime,
        state_machine: TaskStateMachine,
        event_service: TaskEventService,
        repo_source_service: RepoSourceApplicationService,
    ) -> None:
        self.storage = storage
        self.router = router
        self.planning_runtime = planning_runtime
        self.state_machine = state_machine
        self.event_service = event_service
        self.repo_source_service = repo_source_service

    def create_task(self, command: CreateTaskCommand) -> CreateTaskResult:
        session = self.storage.session()
        try:
            workspace_repo = WorkspaceRepository(session)
            task_repo = TaskRepository(session)
            task_plan_repo = TaskPlanRepository(session)
            approval_repo = ApprovalRequestRepository(session)

            recorded_events: list[TaskEvent] = []
            workspace = workspace_repo.get(command.workspace_id)
            if workspace is None:
                raise WorkspaceNotFoundError(
                    "The target workspace does not exist.",
                    details={"workspace_id": command.workspace_id},
                )

            input_payload = dict(command.input_payload)
            try:
                decision = self.router.select_task_type(
                    goal=command.goal,
                    input_payload=input_payload,
                    requested_task_type=command.task_type,
                )
            except TaskRoutingError as exc:
                if exc.code == "task_type_input_mismatch":
                    raise TaskTypeInputMismatchError(
                        exc.message,
                        details=exc.details,
                    ) from exc
                raise InvalidTaskPayloadError(exc.message, details=exc.details) from exc

            repo_source = self._resolve_repo_source_if_needed(
                workspace_id=workspace.id,
                task_type=decision.task_type,
                input_payload=input_payload,
                session=session,
            )

            task = task_repo.add(
                Task(
                    workspace_id=workspace.id,
                    task_type=decision.task_type,
                    goal=command.goal,
                    status="pending",
                    input_payload=input_payload,
                    repo_source_id=repo_source.id if repo_source is not None else None,
                )
            )

            self.state_machine.start_planning(task)
            recorded_events.append(
                self.event_service.record_event(
                    session=session,
                    record=TaskEventRecord(
                        task_id=task.id,
                        event_type="task_started",
                        phase="runtime",
                        summary="Task entered runtime.",
                        payload={
                            "goal": command.goal,
                            "requested_task_type": command.task_type,
                        },
                        correlation_id=f"task:{task.id}",
                    ),
                )
            )
            recorded_events.append(
                self.event_service.record_event(
                    session=session,
                    record=TaskEventRecord(
                        task_id=task.id,
                        event_type="task_type_selected",
                        phase="runtime",
                        summary="Task type selected.",
                        payload={
                            "selected_task_type": decision.task_type,
                            "selection_source": decision.selection_source,
                        },
                        correlation_id=f"task:{task.id}",
                    ),
                )
            )

            plan_draft = self.planning_runtime.draft_plan(
                task_type=decision.task_type,
                goal=command.goal,
                input_payload=input_payload,
                repo_source_id=repo_source.id if repo_source is not None else None,
                repo_source=repo_source,
            )

            task_plan = task_plan_repo.add(
                TaskPlan(
                    task_id=task.id,
                    version=1,
                    status="pending_confirmation",
                    summary=plan_draft["summary"],
                    steps=plan_draft["steps"],
                    required_tools=plan_draft["required_tools"],
                    approval_points=plan_draft["approval_points"],
                )
            )
            recorded_events.append(
                self.event_service.record_event(
                    session=session,
                    record=TaskEventRecord(
                        task_id=task.id,
                        event_type="plan_created",
                        phase="planning",
                        summary="Plan draft created.",
                        payload={
                            "plan_id": task_plan.id,
                            "plan_version": task_plan.version,
                            "summary": task_plan.summary,
                            "step_count": len(task_plan.steps),
                        },
                        correlation_id=f"plan:{task_plan.id}",
                    ),
                )
            )

            approval_request = approval_repo.add(
                ApprovalRequest(
                    task_id=task.id,
                    action_type="plan_confirmation",
                    approval_kind="plan_confirmation",
                    target_type="task_plan",
                    target_id=task_plan.id,
                    reason="Confirm the drafted plan before execution begins.",
                    status="pending",
                    risk_level="medium",
                    snapshot_payload={
                        "plan_id": task_plan.id,
                        "plan_version": task_plan.version,
                        "summary": task_plan.summary,
                        "step_count": len(task_plan.steps),
                    },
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

            self.state_machine.await_plan_confirmation(
                task,
                plan_id=task_plan.id,
                approval_id=approval_request.id,
            )

            session.commit()
            self.event_service.publish_many(recorded_events)

            snapshot = self.get_task_snapshot(task.id, session=session)
            return CreateTaskResult(
                snapshot=snapshot,
                accepted=True,
                next_step="plan_confirmation_required",
            )
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_task_snapshot(
        self,
        task_id: str,
        *,
        session: Session | None = None,
    ) -> TaskSnapshot:
        owns_session = session is None
        active_session = session or self.storage.session()

        try:
            task_repo = TaskRepository(active_session)
            task_plan_repo = TaskPlanRepository(active_session)
            approval_repo = ApprovalRequestRepository(active_session)
            result_repo = TaskResultRepository(active_session)
            wiki_proposal_repo = WikiProposalRepository(active_session)

            task = task_repo.get(task_id)
            if task is None:
                raise TaskNotFoundError(
                    "The requested task does not exist.",
                    details={"task_id": task_id},
                )

            current_plan = task_plan_repo.get_current_for_task(task.id)
            blocking_approval = (
                approval_repo.get(task.blocking_approval_id)
                if task.blocking_approval_id
                else None
            )
            latest_result = result_repo.get_for_task(task.id)
            proposals = wiki_proposal_repo.list_for_task(task.id)
            latest_wiki_proposal = proposals[-1] if proposals else None

            return TaskSnapshot(
                task=task,
                current_plan=current_plan,
                blocking_approval=blocking_approval,
                latest_result=latest_result,
                latest_wiki_proposal=latest_wiki_proposal,
            )
        finally:
            if owns_session:
                active_session.close()

    def regenerate_plan(self, task_id: str) -> TaskSnapshot:
        session = self.storage.session()
        try:
            task_repo = TaskRepository(session)
            task_plan_repo = TaskPlanRepository(session)
            approval_repo = ApprovalRequestRepository(session)

            task = task_repo.get(task_id)
            if task is None:
                raise TaskNotFoundError(
                    "The requested task does not exist.",
                    details={"task_id": task_id},
                )

            current_plan = task_plan_repo.get_current_for_task(task.id)
            if (
                task.status != "awaiting_plan_confirmation"
                or current_plan is None
                or current_plan.status != "pending_confirmation"
            ):
                raise PlanRegenerationNotAllowedError(
                    "The task is not in a state that allows plan regeneration.",
                    details={"task_id": task.id, "task_status": task.status},
                )

            approval = (
                approval_repo.get(task.blocking_approval_id)
                if task.blocking_approval_id
                else None
            )
            if approval is None or approval.status != "pending":
                raise PlanRegenerationNotAllowedError(
                    "Plan regeneration requires a pending plan confirmation approval.",
                    details={"task_id": task.id, "approval_id": task.blocking_approval_id},
                )

            plan_draft = self.planning_runtime.draft_plan(
                task_type=task.task_type,
                goal=task.goal,
                input_payload=task.input_payload,
                repo_source_id=task.repo_source_id,
            )

            current_plan.version += 1
            current_plan.summary = str(plan_draft["summary"])
            current_plan.steps = list(plan_draft["steps"])
            current_plan.required_tools = list(plan_draft["required_tools"])
            current_plan.approval_points = list(plan_draft["approval_points"])

            approval.snapshot_payload = {
                "plan_id": current_plan.id,
                "plan_version": current_plan.version,
                "summary": current_plan.summary,
                "step_count": len(current_plan.steps),
            }

            recorded_events = [
                self.event_service.record_event(
                    session=session,
                    record=TaskEventRecord(
                        task_id=task.id,
                        event_type="plan_created",
                        phase="planning",
                        summary="Plan draft regenerated.",
                        payload={
                            "plan_id": current_plan.id,
                            "plan_version": current_plan.version,
                            "summary": current_plan.summary,
                            "step_count": len(current_plan.steps),
                        },
                        correlation_id=f"plan:{current_plan.id}",
                    ),
                )
            ]

            session.commit()
            self.event_service.publish_many(recorded_events)
            return self.get_task_snapshot(task.id, session=session)
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def list_tasks_for_workspace(self, workspace_id: str) -> list[Task]:
        session = self.storage.session()
        try:
            workspace = WorkspaceRepository(session).get(workspace_id)
            if workspace is None:
                raise WorkspaceNotFoundError(
                    "The target workspace does not exist.",
                    details={"workspace_id": workspace_id},
                )

            return TaskRepository(session).list_by_workspace(workspace_id)
        finally:
            session.close()

    def get_approval(self, approval_id: str) -> ApprovalRequest:
        session = self.storage.session()
        try:
            approval = ApprovalRequestRepository(session).get(approval_id)
            if approval is None:
                raise ApprovalNotFoundError(
                    "The requested approval does not exist.",
                    details={"approval_id": approval_id},
                )

            return approval
        finally:
            session.close()

    def resolve_approval(
        self,
        approval_id: str,
        command: ApprovalResolutionCommand,
    ) -> ApprovalResolutionResult:
        session = self.storage.session()
        try:
            recorded_events: list[TaskEvent] = []
            approval_repo = ApprovalRequestRepository(session)
            task_repo = TaskRepository(session)
            task_plan_repo = TaskPlanRepository(session)
            wiki_proposal_repo = WikiProposalRepository(session)
            wiki_page_repo = WikiPageRepository(session)
            wiki_revision_repo = WikiRevisionRepository(session)

            approval = approval_repo.get(approval_id)
            if approval is None:
                raise ApprovalNotFoundError(
                    "The requested approval does not exist.",
                    details={"approval_id": approval_id},
                )

            task = task_repo.get(approval.task_id)
            if task is None:
                raise TaskNotFoundError(
                    "The approval is attached to a missing task.",
                    details={"task_id": approval.task_id},
                )

            if approval.status != "pending":
                if approval.status == command.resolution:
                    return ApprovalResolutionResult(
                        approval=approval,
                        task_status_after_resolution=task.status,
                        next_step="noop",
                    )

                raise ApprovalAlreadyResolvedError(
                    "The approval has already been resolved.",
                    details={
                        "approval_id": approval.id,
                        "current_status": approval.status,
                    },
                )

            allowed_resolutions = self._allowed_resolutions(approval.approval_kind)
            if command.resolution not in allowed_resolutions:
                raise ApprovalResolutionInvalidError(
                    "The supplied resolution is not valid for this approval.",
                    details={
                        "approval_id": approval.id,
                        "approval_kind": approval.approval_kind,
                        "resolution": command.resolution,
                    },
                )

            approval.status = command.resolution
            approval.resolution_note = command.resolution_note
            approval.resolved_by = command.resolved_by
            approval.resolved_at = utc_now()
            recorded_events.append(
                self.event_service.record_event(
                    session=session,
                    record=TaskEventRecord(
                        task_id=task.id,
                        event_type="approval_resolved",
                        phase="approval",
                        summary="Approval resolved.",
                        payload={
                            "approval_id": approval.id,
                            "approval_kind": approval.approval_kind,
                            "resolution": approval.status,
                        },
                        correlation_id=f"approval:{approval.id}",
                    ),
                )
            )

            if approval.approval_kind == "plan_confirmation":
                current_plan = task_plan_repo.get_current_for_task(task.id)
                if (
                    task.status != "awaiting_plan_confirmation"
                    or current_plan is None
                    or current_plan.id != approval.target_id
                ):
                    raise PlanNotConfirmableError(
                        "The current task is not waiting for plan confirmation.",
                        details={
                            "task_id": task.id,
                            "task_status": task.status,
                            "approval_id": approval.id,
                        },
                    )

                if command.resolution == "approved":
                    current_plan.status = "confirmed"
                    current_plan.confirmed_at = approval.resolved_at
                    self.state_machine.approve_plan(task)
                    recorded_events.append(
                        self.event_service.record_event(
                            session=session,
                            record=TaskEventRecord(
                                task_id=task.id,
                                event_type="plan_confirmed",
                                phase="planning",
                                summary="Plan confirmed.",
                                payload={
                                    "plan_id": current_plan.id,
                                    "confirmed_by": command.resolved_by,
                                },
                                correlation_id=f"plan:{current_plan.id}",
                            ),
                        )
                    )
                    next_step = "worker_resume"
                else:
                    current_plan.status = "rejected"
                    self.state_machine.reject_plan(task)
                    recorded_events.append(
                        self.event_service.record_event(
                            session=session,
                            record=TaskEventRecord(
                                task_id=task.id,
                                event_type="task_cancelled",
                                phase="runtime",
                                summary="Task cancelled.",
                                payload={
                                    "final_status": "cancelled",
                                    "cancel_reason": "plan_rejected",
                                    "triggering_approval_id": approval.id,
                                },
                                correlation_id=f"task:{task.id}",
                            ),
                        )
                    )
                    next_step = "task_cancelled"
            elif approval.approval_kind == "wiki_apply":
                wiki_proposal = wiki_proposal_repo.get(approval.target_id)
                if (
                    task.status != "awaiting_wiki_confirmation"
                    or wiki_proposal is None
                    or wiki_proposal.task_id != task.id
                ):
                    raise ApprovalResolutionInvalidError(
                        "The current task is not waiting for wiki confirmation.",
                        details={
                            "task_id": task.id,
                            "task_status": task.status,
                            "approval_id": approval.id,
                        },
                    )

                wiki_proposal.resolved_at = approval.resolved_at
                if command.resolution == "approved":
                    if wiki_proposal.target_page_id is not None:
                        wiki_page = wiki_page_repo.get(wiki_proposal.target_page_id)
                    else:
                        wiki_page = None

                    if wiki_page is None:
                        wiki_page = wiki_page_repo.add(
                            WikiPage(
                                workspace_id=task.workspace_id,
                                title=wiki_proposal.proposed_title,
                                content=wiki_proposal.proposed_content,
                                source_task_id=task.id,
                            )
                        )
                    else:
                        wiki_page.title = wiki_proposal.proposed_title
                        wiki_page.content = wiki_proposal.proposed_content
                        wiki_page.source_task_id = task.id

                    wiki_revision_repo.add(
                        WikiRevision(
                            page_id=wiki_page.id,
                            content=wiki_proposal.proposed_content,
                            source_task_id=task.id,
                            editor_kind="agent",
                        )
                    )
                    wiki_proposal.target_page_id = wiki_page.id
                    wiki_proposal.status = "applied"
                    recorded_events.append(
                        self.event_service.record_event(
                            session=session,
                            record=TaskEventRecord(
                                task_id=task.id,
                                event_type="wiki_update_applied",
                                phase="knowledge",
                                summary="Wiki proposal applied.",
                                payload={
                                    "proposal_id": wiki_proposal.id,
                                    "page_id": wiki_page.id,
                                    "change_kind": wiki_proposal.change_kind,
                                },
                                correlation_id=f"proposal:{wiki_proposal.id}",
                            ),
                        )
                    )
                elif command.resolution == "rejected":
                    wiki_proposal.status = "rejected"
                else:
                    wiki_proposal.status = "skipped"

                self.state_machine.complete_after_wiki(task)
                recorded_events.append(
                    self.event_service.record_event(
                        session=session,
                        record=TaskEventRecord(
                            task_id=task.id,
                            event_type="task_completed",
                            phase="knowledge",
                            summary="Task completed.",
                            payload={
                                "result_id": task.result_id,
                                "final_status": "completed",
                                "wiki_proposal_id": wiki_proposal.id,
                                "wiki_resolution": command.resolution,
                            },
                            correlation_id=f"task:{task.id}",
                        ),
                    )
                )
                next_step = "task_completed"
            else:
                raise ApprovalResolutionInvalidError(
                    "The approval kind is not supported in the current phase.",
                    details={
                        "approval_id": approval.id,
                        "approval_kind": approval.approval_kind,
                    },
                )

            session.commit()
            self.event_service.publish_many(recorded_events)
            return ApprovalResolutionResult(
                approval=approval,
                task_status_after_resolution=task.status,
                next_step=next_step,
            )
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def _resolve_repo_source_if_needed(
        self,
        *,
        workspace_id: str,
        task_type: str,
        input_payload: dict[str, Any],
        session: Session,
    ) -> Any | None:
        if task_type != "repo_insight":
            self._validate_rag_qa_input(input_payload)
            return None

        repo_source_id = self._get_str(input_payload, "repo_source_id")
        git_url = self._get_str(input_payload, "git_url")

        if repo_source_id is None and git_url is None:
            raise InvalidTaskPayloadError(
                "repo_insight tasks require either git_url or repo_source_id.",
                details={"task_type": task_type},
            )

        repo_source = self.repo_source_service.resolve_repo_source(
            workspace_id=workspace_id,
            repo_source_id=repo_source_id,
            git_url=git_url,
            session=session,
        )
        if repo_source is not None:
            input_payload["repo_source_id"] = repo_source.id
            input_payload["git_url"] = repo_source.display_git_url
        return repo_source

    def _validate_rag_qa_input(self, input_payload: dict[str, Any]) -> None:
        if self._get_str(input_payload, "git_url") or self._get_str(
            input_payload,
            "repo_source_id",
        ):
            raise TaskTypeInputMismatchError(
                "The supplied task_type does not match the input payload.",
                details={"task_type": "rag_qa"},
            )

    def _allowed_resolutions(self, approval_kind: str) -> set[str]:
        if approval_kind == "plan_confirmation":
            return {"approved", "rejected"}
        if approval_kind == "wiki_apply":
            return {"approved", "rejected", "skipped"}
        return {"approved", "rejected"}

    def _get_str(
        self,
        payload: dict[str, Any],
        key: str,
    ) -> str | None:
        value = payload.get(key)
        if value is None:
            return None
        if not isinstance(value, str):
            raise InvalidTaskPayloadError(
                "The request payload contains an invalid field type.",
                details={"field": key},
            )
        stripped = value.strip()
        return stripped or None
