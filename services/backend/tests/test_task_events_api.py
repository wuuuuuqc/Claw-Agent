from __future__ import annotations

import json

from fastapi.testclient import TestClient

from app.storage import StorageRuntime
from app.storage.models import Workspace
from app.storage.repos import WorkspaceRepository


def create_workspace(storage: StorageRuntime) -> Workspace:
    with storage.session() as session:
        workspace = Workspace(
            name="Learning Lab",
            description="Workspace for task event API tests.",
        )
        workspace = WorkspaceRepository(session).add(workspace)
        session.commit()
        return workspace


def test_task_event_replay_returns_ordered_envelopes(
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

    response = client.get(f"/tasks/{task_id}/events")

    assert response.status_code == 200
    payload = response.json()
    assert [event["sequence_no"] for event in payload["events"]] == [1, 2, 3, 4]
    assert [event["event_type"] for event in payload["events"]] == [
        "task_started",
        "task_type_selected",
        "plan_created",
        "approval_requested",
    ]
    assert payload["events"][0]["payload"]["goal"].startswith("Explain this open source")
    assert payload["events"][2]["payload"]["step_count"] == 4

    filtered_response = client.get(f"/tasks/{task_id}/events?after_sequence_no=2")
    assert filtered_response.status_code == 200
    filtered_payload = filtered_response.json()
    assert [event["sequence_no"] for event in filtered_payload["events"]] == [3, 4]
    assert [event["event_type"] for event in filtered_payload["events"]] == [
        "plan_created",
        "approval_requested",
    ]


def test_task_event_sse_stream_continues_after_known_sequence(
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
        json={
            "resolution": "rejected",
            "resolution_note": "Stop after planning.",
        },
    )
    assert resolve_response.status_code == 200

    response = client.get(f"/tasks/{task_id}/events/stream?after_sequence_no=4")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    streamed_lines = [line for line in response.text.splitlines() if line]

    assert streamed_lines[0] == "id: 5"
    assert streamed_lines[1] == "event: task_event"
    first_event = json.loads(streamed_lines[2].removeprefix("data: "))
    assert first_event["sequence_no"] == 5
    assert first_event["event_type"] == "approval_resolved"

    assert streamed_lines[3] == "id: 6"
    assert streamed_lines[4] == "event: task_event"
    second_event = json.loads(streamed_lines[5].removeprefix("data: "))
    assert second_event["sequence_no"] == 6
    assert second_event["event_type"] == "task_cancelled"
    assert second_event["payload"]["triggering_approval_id"] == approval_id
