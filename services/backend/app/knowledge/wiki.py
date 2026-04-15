from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse

from app.storage.models import Task, TaskResult, WikiPage


@dataclass(frozen=True)
class WikiProposalDraft:
    target_page_id: str | None
    proposed_title: str
    proposed_content: str
    change_kind: str
    preview_summary: str


class WikiKnowledgeService:
    def should_suggest_wiki(self, *, task: Task, task_result: TaskResult) -> bool:
        return task.task_type == "repo_insight" and bool(task_result.rendered_markdown.strip())

    def build_proposal(
        self,
        *,
        task: Task,
        task_result: TaskResult,
        existing_page: WikiPage | None,
    ) -> WikiProposalDraft:
        proposed_title = self._proposed_title(task)
        change_kind = "update_page" if existing_page is not None else "create_page"
        target_page_id = existing_page.id if existing_page is not None else None
        return WikiProposalDraft(
            target_page_id=target_page_id,
            proposed_title=proposed_title,
            proposed_content=task_result.rendered_markdown,
            change_kind=change_kind,
            preview_summary=task_result.summary,
        )

    def _proposed_title(self, task: Task) -> str:
        git_url = task.input_payload.get("git_url")
        if isinstance(git_url, str) and git_url.strip():
            parsed = urlparse(git_url)
            repo_name = parsed.path.rstrip("/").split("/")[-1]
            repo_name = repo_name.removesuffix(".git")
            if repo_name:
                return f"{repo_name} Repo Insight"
        return "Repo Insight Summary"
