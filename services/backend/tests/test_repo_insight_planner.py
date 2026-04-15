from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.repo_read.models import RepoDirectoryEntry, RepoSnapshot
from app.task_types.repo_insight import RepoInsightPlanner


@dataclass
class FakeRepoReadService:
    def snapshot_repo_source(self, repo_source_id: str) -> RepoSnapshot:
        return RepoSnapshot(
            repo_source_id=repo_source_id,
            provider="fake",
            default_branch="main",
            commit_sha="abc123def456",
            tree_entries_count=5,
        )

    def list_directory(self, repo_source_id: str, *, path: str = "") -> list[RepoDirectoryEntry]:
        return [
            RepoDirectoryEntry(path="src", entry_type="directory"),
            RepoDirectoryEntry(path="tests", entry_type="directory"),
            RepoDirectoryEntry(path="README.md", entry_type="file", size_bytes=1200),
            RepoDirectoryEntry(path="pyproject.toml", entry_type="file", size_bytes=320),
        ]


def test_repo_insight_planner_uses_repo_context_and_focus_scope() -> None:
    planner = RepoInsightPlanner(
        repo_read_service=FakeRepoReadService(),
        instruction_asset_path=(
            Path(__file__).resolve().parents[1]
            / "app"
            / "instructions"
            / "repo_insight"
            / "planner.md"
        ),
    )

    plan = planner.draft_plan(
        goal="Explain the architecture and extension points.",
        repo_source_id="repo_001",
        input_payload={"focus_scope": ["architecture", "extension_points"]},
    )

    assert "main" in plan.summary
    assert "architecture, extension_points" in plan.summary
    assert any("src" in step for step in plan.steps)
    assert plan.required_tools == ["repo_read"]
    assert plan.approval_points == ["plan_confirmation"]
