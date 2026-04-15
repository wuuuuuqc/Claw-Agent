from __future__ import annotations

from fastapi.testclient import TestClient

from app.storage import StorageRuntime
from app.storage.models import Workspace
from app.storage.repos import WorkspaceRepository


def create_workspace(storage: StorageRuntime) -> Workspace:
    with storage.session() as session:
        workspace = Workspace(
            name="Repo Source Lab",
            description="Workspace for repo source tests.",
        )
        workspace = WorkspaceRepository(session).add(workspace)
        session.commit()
        return workspace


def test_create_repo_source_normalizes_and_deduplicates_by_workspace(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)

    create_response = client.post(
        "/repo-sources",
        json={
            "workspace_id": workspace.id,
            "git_url": "https://github.com/example/project/",
        },
    )

    assert create_response.status_code == 201
    created_repo_source = create_response.json()["repo_source"]
    assert created_repo_source["workspace_id"] == workspace.id
    assert created_repo_source["display_git_url"] == "https://github.com/example/project"
    assert created_repo_source["canonical_git_url"] == "https://github.com/example/project.git"
    assert created_repo_source["last_snapshot_status"] == "pending"

    duplicate_response = client.post(
        "/repo-sources",
        json={
            "workspace_id": workspace.id,
            "git_url": "https://github.com/example/project.git",
        },
    )
    assert duplicate_response.status_code == 201
    duplicate_repo_source = duplicate_response.json()["repo_source"]
    assert duplicate_repo_source["id"] == created_repo_source["id"]

    list_response = client.get(f"/workspaces/{workspace.id}/repo-sources")
    assert list_response.status_code == 200
    listed_repo_sources = list_response.json()["repo_sources"]
    assert len(listed_repo_sources) == 1
    assert listed_repo_sources[0]["id"] == created_repo_source["id"]


def test_private_repo_source_url_is_rejected(
    client: TestClient,
    storage: StorageRuntime,
) -> None:
    workspace = create_workspace(storage)

    response = client.post(
        "/repo-sources",
        json={
            "workspace_id": workspace.id,
            "git_url": "git@github.com:example/private-project.git",
        },
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "repo_source_not_public"

    list_response = client.get(f"/workspaces/{workspace.id}/repo-sources")
    assert list_response.status_code == 200
    assert list_response.json()["repo_sources"] == []
