from __future__ import annotations

from fastapi.testclient import TestClient


def test_create_and_read_tool_omit_secret_ref(client: TestClient) -> None:
    create_response = client.post(
        "/tools",
        json={
            "name": "Repo Reader",
            "tool_kind": "native",
            "transport": "in_process",
            "command_or_url": "repo_read",
            "enabled": True,
            "risk_tags": ["read_only"],
            "timeout_seconds": 15,
            "connection_config": {"workspace_scope": "current"},
            "secret_ref": "vault://tools/repo-read",
            "capability_tags": ["repo_insight"],
        },
    )

    assert create_response.status_code == 201
    created_tool = create_response.json()["tool"]
    assert created_tool["name"] == "Repo Reader"
    assert created_tool["transport"] == "in_process"
    assert created_tool["connection_config"] == {"workspace_scope": "current"}
    assert "secret_ref" not in created_tool

    tool_id = created_tool["id"]

    list_response = client.get("/tools")
    assert list_response.status_code == 200
    list_payload = list_response.json()
    assert len(list_payload["tools"]) == 1
    assert "secret_ref" not in list_payload["tools"][0]

    get_response = client.get(f"/tools/{tool_id}")
    assert get_response.status_code == 200
    assert "secret_ref" not in get_response.json()["tool"]

    update_response = client.patch(
        f"/tools/{tool_id}",
        json={
            "name": "Workspace Repo Reader",
            "connection_config": {"workspace_scope": "all"},
            "secret_ref": "vault://tools/repo-read-updated",
        },
    )
    assert update_response.status_code == 200
    updated_tool = update_response.json()["tool"]
    assert updated_tool["name"] == "Workspace Repo Reader"
    assert updated_tool["connection_config"] == {"workspace_scope": "all"}
    assert "secret_ref" not in updated_tool


def test_tool_enable_disable_and_health_check(client: TestClient) -> None:
    create_response = client.post(
        "/tools",
        json={
            "name": "Knowledge MCP",
            "tool_kind": "mcp",
            "transport": "http",
            "command_or_url": "https://mcp.example.local/health",
            "enabled": True,
            "risk_tags": ["network"],
            "timeout_seconds": 20,
            "connection_config": {"mode": "rag"},
            "capability_tags": ["rag_qa"],
        },
    )
    tool_id = create_response.json()["tool"]["id"]

    disable_response = client.post(f"/tools/{tool_id}/disable")
    assert disable_response.status_code == 200
    assert disable_response.json()["tool"]["enabled"] is False

    disabled_health = client.post(f"/tools/{tool_id}/health-check")
    assert disabled_health.status_code == 200
    disabled_result = disabled_health.json()["health_check"]
    assert disabled_result["health_status"] == "disabled"
    assert disabled_result["tool"]["last_health_status"] == "disabled"
    assert "secret_ref" not in disabled_result["tool"]

    enable_response = client.post(f"/tools/{tool_id}/enable")
    assert enable_response.status_code == 200
    assert enable_response.json()["tool"]["enabled"] is True

    enabled_health = client.post(f"/tools/{tool_id}/health-check")
    assert enabled_health.status_code == 200
    enabled_result = enabled_health.json()["health_check"]
    assert enabled_result["tool_id"] == tool_id
    assert enabled_result["health_status"] == "healthy"
    assert enabled_result["tool"]["last_health_status"] == "healthy"
    assert enabled_result["tool"]["last_checked_at"] is not None

    delete_response = client.delete(f"/tools/{tool_id}")
    assert delete_response.status_code == 204

    missing_response = client.get(f"/tools/{tool_id}")
    assert missing_response.status_code == 404
    assert missing_response.json()["error"]["code"] == "tool_not_found"
