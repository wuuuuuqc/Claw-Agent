from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.storage import StorageRuntime
from app.storage.models import Workspace
from app.storage.repos import WorkspaceRepository
from app.worker import run_worker


def create_workspace(storage: StorageRuntime) -> Workspace:
    with storage.session() as session:
        workspace = Workspace(
            name="Learning Lab",
            description="Workspace for task API tests.",
        )
        workspace = WorkspaceRepository(session).add(workspace)
        session.commit()
        return workspace


def create_and_approve_repo_insight_task(
    client: TestClient,
    *,
    workspace_id: str,
    focus_scope: list[str] | None = None,
) -> str:
    create_response = client.post(
        "/tasks",
        json={
            "workspace_id": workspace_id,
            "goal": "Explain this open source repository and prepare wiki-ready notes.",
            "input_payload": {
                "git_url": "https://github.com/example/project",
                "focus_scope": focus_scope or ["architecture", "entry_points"],
            },
        },
    )
    task_id = create_response.json()["task"]["id"]
    approval_id = client.get(f"/tasks/{task_id}").json()["blocking_approval"]["id"]
    resolve_response = client.post(
        f"/approvals/{approval_id}/resolve",
        json={"resolution": "approved"},
    )
    assert resolve_response.status_code == 200
    assert resolve_response.json()["task_status_after_resolution"] == "executing"
    assert resolve_response.json()["next_step"] == "worker_resume"
    return task_id


def test_create_repo_insight_task_generates_plan_confirmation(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)

    response = client.post(
        "/tasks",
        json={
            "workspace_id": workspace.id,
            "goal": "Explain this open source repository and prepare wiki-ready notes.",
            "input_payload": {
                "git_url": "https://github.com/example/project",
                "focus_scope": ["architecture", "module_boundaries"],
            },
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["accepted"] is True
    assert payload["next_step"] == "plan_confirmation_required"
    assert payload["task"]["task_type"] == "repo_insight"
    assert payload["task"]["status"] == "awaiting_plan_confirmation"
    assert payload["task"]["repo_source_id"] is not None
    assert "current_plan" not in payload

    task_response = client.get(f"/tasks/{payload['task']['id']}")
    assert task_response.status_code == 200
    task_payload = task_response.json()
    assert task_payload["current_plan"]["status"] == "pending_confirmation"
    assert task_payload["current_plan"]["required_tools"] == ["repo_read"]
    assert task_payload["blocking_approval"]["approval_kind"] == "plan_confirmation"
    assert task_payload["blocking_approval"]["status"] == "pending"

    list_response = client.get(f"/workspaces/{workspace.id}/tasks")
    assert list_response.status_code == 200
    assert len(list_response.json()["tasks"]) == 1


def test_create_task_rejects_mismatched_explicit_task_type(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)

    response = client.post(
        "/tasks",
        json={
            "workspace_id": workspace.id,
            "goal": "Answer a question about the workspace.",
            "task_type": "rag_qa",
            "input_payload": {
                "git_url": "https://github.com/example/project",
            },
        },
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "task_type_input_mismatch"


def test_rejecting_plan_confirmation_cancels_task(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)
    create_response = client.post(
        "/tasks",
        json={
            "workspace_id": workspace.id,
            "goal": "Explain this open source repository and prepare wiki-ready notes.",
            "input_payload": {
                "git_url": "https://github.com/example/project",
            },
        },
    )
    task_payload = create_response.json()
    task_id = task_payload["task"]["id"]
    task_detail_response = client.get(f"/tasks/{task_id}")
    approval_id = task_detail_response.json()["blocking_approval"]["id"]

    resolve_response = client.post(
        f"/approvals/{approval_id}/resolve",
        json={
            "resolution": "rejected",
            "resolution_note": "Stop after planning.",
        },
    )

    assert resolve_response.status_code == 200
    resolve_payload = resolve_response.json()
    assert resolve_payload["approval"]["status"] == "rejected"
    assert resolve_payload["task_status_after_resolution"] == "cancelled"
    assert resolve_payload["next_step"] == "task_cancelled"

    task_response = client.get(f"/tasks/{task_id}")
    assert task_response.status_code == 200
    refreshed_task = task_response.json()
    assert refreshed_task["task"]["status"] == "cancelled"
    assert refreshed_task["task"]["blocking_approval_id"] is None
    assert refreshed_task["current_plan"]["status"] == "rejected"
    assert refreshed_task["blocking_approval"] is None


def test_create_task_rejects_private_repo_url_before_planning(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)

    response = client.post(
        "/tasks",
        json={
            "workspace_id": workspace.id,
            "goal": "Explain this repository.",
            "input_payload": {
                "git_url": "git@github.com:example/private-project.git",
            },
        },
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "repo_source_not_public"

    list_response = client.get(f"/workspaces/{workspace.id}/tasks")
    assert list_response.status_code == 200
    assert list_response.json()["tasks"] == []


def test_regenerate_plan_replaces_pending_draft_before_confirmation(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)
    create_response = client.post(
        "/tasks",
        json={
            "workspace_id": workspace.id,
            "goal": "Explain this open source repository and prepare wiki-ready notes.",
            "input_payload": {
                "git_url": "https://github.com/example/project",
                "focus_scope": ["architecture"],
            },
        },
    )
    task_id = create_response.json()["task"]["id"]

    regenerate_response = client.post(f"/tasks/{task_id}/plan/regenerate")
    assert regenerate_response.status_code == 200
    payload = regenerate_response.json()
    assert payload["current_plan"]["version"] == 2
    assert payload["current_plan"]["status"] == "pending_confirmation"
    assert payload["blocking_approval"]["snapshot_payload"]["plan_version"] == 2
    assert "architecture" in payload["current_plan"]["summary"]


def test_confirmed_plan_cannot_be_regenerated(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)
    create_response = client.post(
        "/tasks",
        json={
            "workspace_id": workspace.id,
            "goal": "Explain this open source repository and prepare wiki-ready notes.",
            "input_payload": {
                "git_url": "https://github.com/example/project",
            },
        },
    )
    task_id = create_response.json()["task"]["id"]
    task_detail_response = client.get(f"/tasks/{task_id}")
    approval_id = task_detail_response.json()["blocking_approval"]["id"]

    resolve_response = client.post(
        f"/approvals/{approval_id}/resolve",
        json={"resolution": "approved"},
    )
    assert resolve_response.status_code == 200

    regenerate_response = client.post(f"/tasks/{task_id}/plan/regenerate")
    assert regenerate_response.status_code == 409
    assert regenerate_response.json()["error"]["code"] == "plan_regeneration_not_allowed"


def test_worker_executes_confirmed_repo_insight_task_and_creates_wiki_proposal(
    app: FastAPI,
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)
    task_id = create_and_approve_repo_insight_task(
        client,
        workspace_id=workspace.id,
    )

    processed_count = run_worker(
        once=True,
        task_result_service=app.state.task_result_service,
    )
    assert processed_count == 1

    refreshed_task_response = client.get(f"/tasks/{task_id}")
    assert refreshed_task_response.status_code == 200
    payload = refreshed_task_response.json()
    assert payload["task"]["status"] == "awaiting_wiki_confirmation"
    assert payload["blocking_approval"]["approval_kind"] == "wiki_apply"
    assert payload["blocking_approval"]["status"] == "pending"
    assert payload["latest_result"]["summary"].startswith("Reviewed `main`")
    assert payload["latest_result"]["result_payload"]["snapshot"]["commit_sha"] == (
        "abc123def456"
    )
    assert payload["latest_result"]["result_payload"]["focus_scope"] == [
        "architecture",
        "entry_points",
    ]
    assert payload["latest_result"]["result_payload"]["source_summary"] == {
        "root_entry_count": 4,
        "inspected_file_count": 2,
    }
    assert "## Key Findings" in payload["latest_result"]["rendered_markdown"]
    assert payload["latest_wiki_proposal"]["status"] == "pending"
    assert payload["latest_wiki_proposal"]["change_kind"] == "create_page"
    assert payload["latest_wiki_proposal"]["proposed_title"] == "project Repo Insight"

    events_response = client.get(f"/tasks/{task_id}/events")
    assert events_response.status_code == 200
    event_types = [event["event_type"] for event in events_response.json()["events"]]
    assert event_types == [
        "task_started",
        "task_type_selected",
        "plan_created",
        "approval_requested",
        "approval_resolved",
        "plan_confirmed",
        "tool_call_requested",
        "tool_call_started",
        "tool_call_finished",
        "tool_call_requested",
        "tool_call_started",
        "tool_call_finished",
        "tool_call_requested",
        "tool_call_started",
        "tool_call_finished",
        "tool_call_requested",
        "tool_call_started",
        "tool_call_finished",
        "wiki_update_suggested",
        "approval_requested",
    ]


def test_applying_wiki_proposal_writes_page_and_completes_task(
    app: FastAPI,
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)
    task_id = create_and_approve_repo_insight_task(
        client,
        workspace_id=workspace.id,
    )
    run_worker(
        once=True,
        task_result_service=app.state.task_result_service,
    )

    awaiting_payload = client.get(f"/tasks/{task_id}").json()
    approval_id = awaiting_payload["blocking_approval"]["id"]
    proposal_id = awaiting_payload["latest_wiki_proposal"]["id"]

    proposal_response = client.get(f"/wiki-proposals/{proposal_id}")
    assert proposal_response.status_code == 200
    assert "Repo Insight Result" in proposal_response.json()["wiki_proposal"]["proposed_content"]

    resolve_response = client.post(
        f"/approvals/{approval_id}/resolve",
        json={"resolution": "approved"},
    )
    assert resolve_response.status_code == 200
    assert resolve_response.json()["task_status_after_resolution"] == "completed"
    assert resolve_response.json()["next_step"] == "task_completed"

    task_response = client.get(f"/tasks/{task_id}")
    payload = task_response.json()
    assert payload["task"]["status"] == "completed"
    assert payload["blocking_approval"] is None
    assert payload["latest_wiki_proposal"]["status"] == "applied"

    page_id = payload["latest_wiki_proposal"]["target_page_id"]
    page_response = client.get(f"/wiki-pages/{page_id}")
    assert page_response.status_code == 200
    assert page_response.json()["wiki_page"]["title"] == "project Repo Insight"
    assert "Repo Insight Result" in page_response.json()["wiki_page"]["content"]

    list_response = client.get(f"/workspaces/{workspace.id}/wiki-pages")
    assert list_response.status_code == 200
    assert len(list_response.json()["wiki_pages"]) == 1

    events_response = client.get(f"/tasks/{task_id}/events")
    event_types = [event["event_type"] for event in events_response.json()["events"]]
    assert event_types[-2:] == ["wiki_update_applied", "task_completed"]


def test_rejecting_wiki_proposal_still_completes_task_without_page(
    app: FastAPI,
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)
    task_id = create_and_approve_repo_insight_task(
        client,
        workspace_id=workspace.id,
    )
    run_worker(
        once=True,
        task_result_service=app.state.task_result_service,
    )

    awaiting_payload = client.get(f"/tasks/{task_id}").json()
    approval_id = awaiting_payload["blocking_approval"]["id"]

    resolve_response = client.post(
        f"/approvals/{approval_id}/resolve",
        json={"resolution": "rejected"},
    )
    assert resolve_response.status_code == 200
    assert resolve_response.json()["task_status_after_resolution"] == "completed"
    assert resolve_response.json()["next_step"] == "task_completed"

    task_response = client.get(f"/tasks/{task_id}")
    payload = task_response.json()
    assert payload["task"]["status"] == "completed"
    assert payload["blocking_approval"] is None
    assert payload["latest_wiki_proposal"]["status"] == "rejected"

    list_response = client.get(f"/workspaces/{workspace.id}/wiki-pages")
    assert list_response.status_code == 200
    assert list_response.json()["wiki_pages"] == []
