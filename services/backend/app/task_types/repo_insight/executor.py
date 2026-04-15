from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.repo_read import RepoDirectoryEntry, RepoReadService


class RepoInsightToolTrace(BaseModel):
    tool_name: str
    action: str
    input_summary: dict[str, object] = Field(default_factory=dict)
    output_summary: dict[str, object] = Field(default_factory=dict)


class RepoInsightExecutionResult(BaseModel):
    summary: str
    result_payload: dict[str, object]
    rendered_markdown: str
    tool_traces: list[RepoInsightToolTrace]


class RepoInsightExecutor:
    def __init__(self, *, repo_read_service: RepoReadService) -> None:
        self.repo_read_service = repo_read_service

    def execute(
        self,
        *,
        goal: str,
        repo_source_id: str,
        input_payload: dict[str, Any],
    ) -> RepoInsightExecutionResult:
        focus_scope = self._coerce_focus_scope(input_payload.get("focus_scope"))
        snapshot = self.repo_read_service.snapshot_repo_source(repo_source_id)
        tool_traces = [
            RepoInsightToolTrace(
                tool_name="repo_read",
                action="snapshot_repo_source",
                input_summary={"repo_source_id": repo_source_id},
                output_summary={
                    "default_branch": snapshot.default_branch,
                    "commit_sha": snapshot.commit_sha,
                    "tree_entries_count": snapshot.tree_entries_count,
                },
            )
        ]

        root_entries = self.repo_read_service.list_directory(repo_source_id)
        tool_traces.append(
            RepoInsightToolTrace(
                tool_name="repo_read",
                action="list_directory",
                input_summary={"repo_source_id": repo_source_id, "path": ""},
                output_summary={
                    "entry_count": len(root_entries),
                    "entries": [entry.path for entry in root_entries[:6]],
                },
            )
        )

        inspected_files: list[dict[str, object]] = []
        root_file_paths = {
            entry.path for entry in root_entries if entry.entry_type == "file"
        }
        for path in ("README.md", "pyproject.toml", "package.json"):
            if path not in root_file_paths:
                continue
            file_content = self.repo_read_service.read_file(repo_source_id, path=path)
            excerpt = self._excerpt(file_content.content)
            inspected_files.append(
                {
                    "path": path,
                    "size_bytes": file_content.size_bytes,
                    "excerpt": excerpt,
                }
            )
            tool_traces.append(
                RepoInsightToolTrace(
                    tool_name="repo_read",
                    action="read_file",
                    input_summary={"repo_source_id": repo_source_id, "path": path},
                    output_summary={
                        "path": path,
                        "size_bytes": file_content.size_bytes,
                        "excerpt": excerpt,
                    },
                )
            )

        normalized_focus_scope = focus_scope or [
            "architecture",
            "module_boundaries",
            "entry_points",
        ]
        key_findings = self._build_findings(
            goal=goal,
            root_entries=root_entries,
            inspected_files=inspected_files,
            focus_scope=normalized_focus_scope,
        )
        summary = (
            f"Reviewed `{snapshot.default_branch}` at `{snapshot.commit_sha}`, mapped "
            f"{len(root_entries)} root entries, and prepared repo-insight findings "
            f"for {', '.join(normalized_focus_scope)}."
        )
        result_payload = {
            "goal": goal,
            "repo_source_id": repo_source_id,
            "focus_scope": normalized_focus_scope,
            "snapshot": {
                "provider": snapshot.provider,
                "default_branch": snapshot.default_branch,
                "commit_sha": snapshot.commit_sha,
                "tree_entries_count": snapshot.tree_entries_count,
            },
            "root_entries": [
                {
                    "path": entry.path,
                    "entry_type": entry.entry_type,
                    "size_bytes": entry.size_bytes,
                }
                for entry in root_entries
            ],
            "inspected_files": inspected_files,
            "key_findings": key_findings,
            "source_summary": {
                "root_entry_count": len(root_entries),
                "inspected_file_count": len(inspected_files),
            },
        }
        rendered_markdown = self._render_markdown(
            summary=summary,
            snapshot_branch=snapshot.default_branch,
            snapshot_commit=snapshot.commit_sha,
            focus_scope=normalized_focus_scope,
            root_entries=root_entries,
            inspected_files=inspected_files,
            key_findings=key_findings,
        )
        return RepoInsightExecutionResult(
            summary=summary,
            result_payload=result_payload,
            rendered_markdown=rendered_markdown,
            tool_traces=tool_traces,
        )

    def _build_findings(
        self,
        *,
        goal: str,
        root_entries: list[RepoDirectoryEntry],
        inspected_files: list[dict[str, object]],
        focus_scope: list[str],
    ) -> list[str]:
        directory_entries = [entry.path for entry in root_entries if entry.entry_type == "directory"]
        file_entries = [entry.path for entry in root_entries if entry.entry_type == "file"]
        findings = [
            (
                "The repository root is organized around "
                f"{', '.join(directory_entries) if directory_entries else 'a small set of files'}, "
                "which gives a quick map for deeper inspection."
            ),
            (
                "The requested focus scope is "
                f"{', '.join(focus_scope)}, so the result emphasizes structure and reading order "
                "instead of execution side effects."
            ),
        ]
        if file_entries:
            findings.append(
                "Representative root files include "
                f"{', '.join(file_entries[:3])}, which can anchor follow-up study."
            )
        if inspected_files:
            findings.append(
                "Inspected files yielded quick signals from "
                f"{', '.join(file['path'] for file in inspected_files)}."
            )
        findings.append(
            "The final write-up is aligned to the original goal: "
            f"{goal.strip()}"
        )
        return findings

    def _render_markdown(
        self,
        *,
        summary: str,
        snapshot_branch: str,
        snapshot_commit: str,
        focus_scope: list[str],
        root_entries: list[RepoDirectoryEntry],
        inspected_files: list[dict[str, object]],
        key_findings: list[str],
    ) -> str:
        lines = [
            "# Repo Insight Result",
            "",
            summary,
            "",
            "## Snapshot",
            "",
            f"- Default branch: `{snapshot_branch}`",
            f"- Commit: `{snapshot_commit}`",
            f"- Focus scope: {', '.join(focus_scope)}",
            "",
            "## Root Entries",
            "",
        ]
        lines.extend(
            f"- `{entry.path}` ({entry.entry_type})"
            for entry in root_entries
        )
        if inspected_files:
            lines.extend(
                [
                    "",
                    "## Inspected Files",
                    "",
                ]
            )
            lines.extend(
                f"- `{file['path']}`: {file['excerpt']}"
                for file in inspected_files
            )
        lines.extend(
            [
                "",
                "## Key Findings",
                "",
            ]
        )
        lines.extend(f"- {finding}" for finding in key_findings)
        return "\n".join(lines)

    def _coerce_focus_scope(self, value: object | None) -> list[str]:
        if value is None:
            return []
        if not isinstance(value, list):
            return []
        normalized: list[str] = []
        for item in value:
            if not isinstance(item, str):
                continue
            cleaned = item.strip()
            if cleaned:
                normalized.append(cleaned)
        return normalized

    def _excerpt(self, value: str, *, max_length: int = 160) -> str:
        collapsed = " ".join(value.split())
        if len(collapsed) <= max_length:
            return collapsed
        return f"{collapsed[: max_length - 3]}..."
