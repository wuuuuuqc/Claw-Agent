from __future__ import annotations

from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from app.config import Settings
from app.storage import create_storage_runtime
from app.storage.models import (
    ApprovalRequest,
    RepoSource,
    Task,
    TaskEvent,
    TaskPlan,
    TaskResult,
    ToolDefinition,
    WikiPage,
    WikiProposal,
    WikiRevision,
    Workspace,
)
from app.storage.repos import (
    ApprovalRequestRepository,
    RepoSourceRepository,
    TaskEventRepository,
    TaskPlanRepository,
    TaskRepository,
    TaskResultRepository,
    ToolDefinitionRepository,
    WikiPageRepository,
    WikiProposalRepository,
    WikiRevisionRepository,
    WorkspaceRepository,
)


def create_test_storage(tmp_path) -> object:
    database_path = tmp_path / "claw_agent_test.db"
    settings = Settings(
        database_url=f"sqlite+pysqlite:///{database_path.as_posix()}",
        storage_echo=False,
    )
    storage = create_storage_runtime(settings)
    storage.create_schema()
    return storage


def test_storage_models_expose_expected_columns() -> None:
    assert sorted(Workspace.__table__.columns.keys()) == [
        "created_at",
        "description",
        "id",
        "name",
        "updated_at",
    ]
    assert sorted(RepoSource.__table__.columns.keys()) == [
        "canonical_git_url",
        "created_at",
        "default_branch",
        "display_git_url",
        "id",
        "last_snapshot_at",
        "last_snapshot_commit",
        "last_snapshot_status",
        "updated_at",
        "workspace_id",
    ]
    assert sorted(Task.__table__.columns.keys()) == [
        "blocking_approval_id",
        "completed_at",
        "created_at",
        "failed_at",
        "goal",
        "id",
        "input_payload",
        "plan_id",
        "repo_source_id",
        "result_id",
        "status",
        "task_type",
        "updated_at",
        "workspace_id",
    ]
    assert sorted(TaskPlan.__table__.columns.keys()) == [
        "approval_points",
        "confirmed_at",
        "created_at",
        "id",
        "required_tools",
        "status",
        "steps",
        "summary",
        "task_id",
        "version",
    ]
    assert sorted(TaskEvent.__table__.columns.keys()) == [
        "correlation_id",
        "created_at",
        "event_type",
        "id",
        "payload",
        "phase",
        "sequence_no",
        "summary",
        "task_id",
    ]
    assert sorted(TaskResult.__table__.columns.keys()) == [
        "created_at",
        "id",
        "rendered_markdown",
        "result_payload",
        "summary",
        "task_id",
    ]
    assert sorted(ToolDefinition.__table__.columns.keys()) == [
        "capability_tags",
        "command_or_url",
        "connection_config",
        "created_at",
        "enabled",
        "id",
        "last_checked_at",
        "last_health_status",
        "name",
        "risk_tags",
        "secret_ref",
        "timeout_seconds",
        "tool_kind",
        "transport",
        "updated_at",
    ]
    assert sorted(ApprovalRequest.__table__.columns.keys()) == [
        "action_type",
        "approval_kind",
        "created_at",
        "id",
        "reason",
        "resolution_note",
        "resolved_at",
        "resolved_by",
        "risk_level",
        "snapshot_payload",
        "status",
        "target_id",
        "target_type",
        "task_id",
    ]
    assert sorted(WikiPage.__table__.columns.keys()) == [
        "content",
        "created_at",
        "id",
        "source_task_id",
        "title",
        "updated_at",
        "workspace_id",
    ]
    assert sorted(WikiRevision.__table__.columns.keys()) == [
        "content",
        "created_at",
        "editor_kind",
        "id",
        "page_id",
        "source_task_id",
    ]
    assert sorted(WikiProposal.__table__.columns.keys()) == [
        "change_kind",
        "created_at",
        "id",
        "preview_summary",
        "proposed_content",
        "proposed_title",
        "resolved_at",
        "status",
        "target_page_id",
        "task_id",
    ]


def test_storage_repositories_support_minimal_crud(tmp_path) -> None:
    storage = create_test_storage(tmp_path)

    with storage.session() as session:
        workspace_repo = WorkspaceRepository(session)
        repo_source_repo = RepoSourceRepository(session)
        task_repo = TaskRepository(session)
        task_plan_repo = TaskPlanRepository(session)
        task_event_repo = TaskEventRepository(session)
        task_result_repo = TaskResultRepository(session)
        tool_repo = ToolDefinitionRepository(session)
        approval_repo = ApprovalRequestRepository(session)
        wiki_page_repo = WikiPageRepository(session)
        wiki_revision_repo = WikiRevisionRepository(session)
        wiki_proposal_repo = WikiProposalRepository(session)

        workspace = workspace_repo.add(
            Workspace(
                name="Repo Reading Lab",
                description="Workspace for persistence skeleton testing.",
            )
        )
        repo_source = repo_source_repo.add(
            RepoSource(
                workspace_id=workspace.id,
                canonical_git_url="https://github.com/example/project.git",
                display_git_url="https://github.com/example/project",
                default_branch="main",
                last_snapshot_status="ready",
            )
        )
        task = task_repo.add(
            Task(
                workspace_id=workspace.id,
                task_type="repo_insight",
                goal="Explain the project structure.",
                status="planning",
                input_payload={"git_url": repo_source.display_git_url},
                repo_source_id=repo_source.id,
            )
        )
        task_plan = task_plan_repo.add(
            TaskPlan(
                task_id=task.id,
                version=1,
                status="pending_confirmation",
                summary="Inspect repository structure and summarize findings.",
                steps=["normalize repo", "read tree", "summarize"],
                required_tools=["repo_read"],
                approval_points=["plan_confirmation"],
            )
        )
        task_event = task_event_repo.add(
            TaskEvent(
                task_id=task.id,
                sequence_no=1,
                event_type="plan_created",
                phase="planning",
                summary="Planner created the initial plan.",
                correlation_id=f"plan:{task_plan.id}",
                payload={"plan_id": task_plan.id},
            )
        )
        task_result = task_result_repo.add(
            TaskResult(
                task_id=task.id,
                summary="Architecture summary",
                result_payload={"modules": ["api", "runtime"]},
                rendered_markdown="# Summary\n\n- api\n- runtime",
            )
        )
        tool_definition = tool_repo.add(
            ToolDefinition(
                name="Repo Reader",
                tool_kind="native",
                transport="in_process",
                command_or_url="repo_read",
                enabled=True,
                risk_tags=["read_only"],
                timeout_seconds=30,
                connection_config={"mode": "snapshot"},
                capability_tags=["repo", "read"],
            )
        )
        approval_request = approval_repo.add(
            ApprovalRequest(
                task_id=task.id,
                action_type="plan_confirmation",
                approval_kind="plan_confirmation",
                target_type="task_plan",
                target_id=task_plan.id,
                reason="The plan should be confirmed before execution.",
                status="pending",
                risk_level="medium",
                snapshot_payload={"plan_id": task_plan.id},
            )
        )
        wiki_page = wiki_page_repo.add(
            WikiPage(
                workspace_id=workspace.id,
                title="Project Overview",
                content="Initial overview content.",
                source_task_id=task.id,
            )
        )
        wiki_revision = wiki_revision_repo.add(
            WikiRevision(
                page_id=wiki_page.id,
                content=wiki_page.content,
                source_task_id=task.id,
                editor_kind="agent",
            )
        )
        wiki_proposal = wiki_proposal_repo.add(
            WikiProposal(
                task_id=task.id,
                target_page_id=wiki_page.id,
                proposed_title="Project Overview",
                proposed_content="Expanded overview content.",
                change_kind="update",
                status="pending",
                preview_summary="Expand architecture summary.",
            )
        )

        task.plan_id = task_plan.id
        task.result_id = task_result.id
        task.blocking_approval_id = approval_request.id
        task.status = "awaiting_plan_confirmation"
        approval_request.status = "approved"
        approval_request.resolved_by = "user_001"
        approval_request.resolution_note = "Looks good."
        approval_request.resolved_at = datetime.now(timezone.utc)
        wiki_proposal.status = "approved"
        wiki_proposal.resolved_at = datetime.now(timezone.utc)
        wiki_page.content = "Updated overview content."
        tool_definition.enabled = False
        session.commit()

    with storage.session() as session:
        workspace_repo = WorkspaceRepository(session)
        repo_source_repo = RepoSourceRepository(session)
        task_repo = TaskRepository(session)
        task_plan_repo = TaskPlanRepository(session)
        task_event_repo = TaskEventRepository(session)
        task_result_repo = TaskResultRepository(session)
        tool_repo = ToolDefinitionRepository(session)
        approval_repo = ApprovalRequestRepository(session)
        wiki_page_repo = WikiPageRepository(session)
        wiki_revision_repo = WikiRevisionRepository(session)
        wiki_proposal_repo = WikiProposalRepository(session)

        saved_workspace = workspace_repo.get(workspace.id)
        assert saved_workspace is not None
        assert saved_workspace.description == "Workspace for persistence skeleton testing."

        saved_repo_source = repo_source_repo.find_by_workspace_and_url(
            workspace.id,
            "https://github.com/example/project.git",
        )
        assert saved_repo_source is not None
        assert saved_repo_source.default_branch == "main"

        saved_task = task_repo.get(task.id)
        assert saved_task is not None
        assert saved_task.status == "awaiting_plan_confirmation"
        assert saved_task.plan_id == task_plan.id
        assert saved_task.result_id == task_result.id
        assert saved_task.blocking_approval_id == approval_request.id

        current_plan = task_plan_repo.get_current_for_task(task.id)
        assert current_plan is not None
        assert current_plan.summary.startswith("Inspect repository structure")

        task_events = task_event_repo.list_for_task(task.id)
        assert [event.sequence_no for event in task_events] == [1]
        assert task_events[0].correlation_id == f"plan:{task_plan.id}"

        saved_result = task_result_repo.get_for_task(task.id)
        assert saved_result is not None
        assert saved_result.result_payload["modules"] == ["api", "runtime"]

        assert tool_repo.list_enabled() == []

        approvals = approval_repo.list_for_task(task.id)
        assert len(approvals) == 1
        assert approvals[0].status == "approved"
        assert approvals[0].resolved_by == "user_001"

        wiki_pages = wiki_page_repo.list_by_workspace(workspace.id)
        assert len(wiki_pages) == 1
        assert wiki_pages[0].content == "Updated overview content."

        revisions = wiki_revision_repo.list_for_page(wiki_page.id)
        assert len(revisions) == 1
        assert revisions[0].editor_kind == "agent"

        proposals = wiki_proposal_repo.list_for_task(task.id)
        assert len(proposals) == 1
        assert proposals[0].status == "approved"

    storage.dispose()


def test_repo_source_enforces_workspace_url_uniqueness(tmp_path) -> None:
    storage = create_test_storage(tmp_path)

    with storage.session() as session:
        workspace = Workspace(name="Duplicate Guard", description=None)
        session.add(workspace)
        session.flush()

        session.add(
            RepoSource(
                workspace_id=workspace.id,
                canonical_git_url="https://github.com/example/project.git",
                display_git_url="https://github.com/example/project",
            )
        )
        session.commit()

    with storage.session() as session:
        duplicate = RepoSource(
            workspace_id=workspace.id,
            canonical_git_url="https://github.com/example/project.git",
            display_git_url="https://github.com/example/project",
        )
        session.add(duplicate)

        with pytest.raises(IntegrityError):
            session.commit()

    storage.dispose()
