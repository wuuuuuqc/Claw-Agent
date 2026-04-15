from __future__ import annotations

from dataclasses import dataclass
import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

from app.application.errors import ApplicationError
from app.repo_read.models import RepoDirectoryEntry, RepoFileContent, RepoSnapshot
from app.repo_read.provider import RepoReadProvider
from app.storage.models import RepoSource


class RepoReadError(ApplicationError):
    status_code = 409
    code = "repo_read_error"


class RepoReadUnsupportedHostError(RepoReadError):
    code = "repo_read_unsupported_host"


class RepoReadPathInvalidError(RepoReadError):
    status_code = 400
    code = "repo_read_path_invalid"


class RepoReadPathNotFoundError(RepoReadError):
    status_code = 404
    code = "repo_read_path_not_found"


@dataclass(frozen=True)
class GitHubRepoReference:
    owner: str
    repo: str


@dataclass
class GitHubSnapshotState:
    snapshot: RepoSnapshot
    tree_entries: list[dict[str, object]]


class GitHubRepoReadProvider(RepoReadProvider):
    provider_name = "github"

    def __init__(self, *, timeout_seconds: float = 20.0) -> None:
        self.timeout_seconds = timeout_seconds
        self._snapshot_cache: dict[str, GitHubSnapshotState] = {}

    def supports(self, repo_source: RepoSource) -> bool:
        hostname = (urlparse(repo_source.canonical_git_url).hostname or "").lower()
        return hostname == "github.com"

    def snapshot(self, repo_source: RepoSource) -> RepoSnapshot:
        reference = self._parse_reference(repo_source)
        repo_payload = self._get_json(
            f"https://api.github.com/repos/{reference.owner}/{reference.repo}"
        )
        default_branch = str(repo_payload["default_branch"])

        branch_payload = self._get_json(
            f"https://api.github.com/repos/{reference.owner}/{reference.repo}/branches/{quote(default_branch)}"
        )
        commit_sha = str(branch_payload["commit"]["sha"])

        tree_payload = self._get_json(
            f"https://api.github.com/repos/{reference.owner}/{reference.repo}/git/trees/{quote(default_branch)}?recursive=1"
        )
        tree_entries = list(tree_payload.get("tree", []))

        snapshot = RepoSnapshot(
            repo_source_id=repo_source.id,
            provider=self.provider_name,
            default_branch=default_branch,
            commit_sha=commit_sha,
            tree_entries_count=len(tree_entries),
        )
        self._snapshot_cache[repo_source.id] = GitHubSnapshotState(
            snapshot=snapshot,
            tree_entries=tree_entries,
        )
        return snapshot

    def list_directory(self, repo_source: RepoSource, path: str) -> list[RepoDirectoryEntry]:
        state = self._ensure_snapshot(repo_source)
        normalized_path = self._normalize_path(path, allow_empty=True)
        prefix = f"{normalized_path}/" if normalized_path else ""

        children: dict[str, RepoDirectoryEntry] = {}
        for entry in state.tree_entries:
            entry_path = str(entry["path"])
            if normalized_path and entry_path == normalized_path:
                continue
            if prefix and not entry_path.startswith(prefix):
                continue
            if not prefix and "/" not in entry_path:
                child_name = entry_path
            else:
                if not prefix:
                    child_name = entry_path.split("/", 1)[0]
                else:
                    remainder = entry_path[len(prefix) :]
                    if not remainder:
                        continue
                    child_name = remainder.split("/", 1)[0]

            child_path = f"{prefix}{child_name}" if prefix else child_name
            if child_path in children:
                continue

            if "/" in child_name or not child_name:
                continue

            if self._path_exists_as_directory(state.tree_entries, child_path):
                children[child_path] = RepoDirectoryEntry(
                    path=child_path,
                    entry_type="directory",
                )
                continue

            entry_payload = self._find_entry(state.tree_entries, child_path)
            if entry_payload is None:
                continue

            children[child_path] = RepoDirectoryEntry(
                path=child_path,
                entry_type="file",
                size_bytes=self._as_int(entry_payload.get("size")),
            )

        if normalized_path and not children and not self._path_exists_as_directory(
            state.tree_entries,
            normalized_path,
        ):
            raise RepoReadPathNotFoundError(
                "The requested directory path does not exist in the repository snapshot.",
                details={"path": normalized_path},
            )

        return sorted(
            children.values(),
            key=lambda entry: (entry.entry_type != "directory", entry.path.lower()),
        )

    def read_file(self, repo_source: RepoSource, path: str) -> RepoFileContent:
        state = self._ensure_snapshot(repo_source)
        normalized_path = self._normalize_path(path, allow_empty=False)
        entry_payload = self._find_entry(state.tree_entries, normalized_path)
        if entry_payload is None or str(entry_payload.get("type")) != "blob":
            raise RepoReadPathNotFoundError(
                "The requested file path does not exist in the repository snapshot.",
                details={"path": normalized_path},
            )

        branch = state.snapshot.default_branch
        reference = self._parse_reference(repo_source)
        raw_url = (
            f"https://raw.githubusercontent.com/"
            f"{reference.owner}/{reference.repo}/{quote(branch)}/{quote(normalized_path, safe='/')}"
        )
        request = Request(
            raw_url,
            headers={"User-Agent": "Claw-Agent/0.1"},
            method="GET",
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                content_bytes = response.read()
        except HTTPError as exc:
            raise RepoReadPathNotFoundError(
                "The requested file path could not be loaded from the repository.",
                details={"path": normalized_path},
            ) from exc
        except TimeoutError as exc:
            raise RepoReadError(
                "Reading repository file content timed out.",
                details={"path": normalized_path},
            ) from exc
        except URLError as exc:
            raise RepoReadError(
                "The repository file content could not be loaded.",
                details={"path": normalized_path},
            ) from exc

        return RepoFileContent(
            path=normalized_path,
            content=content_bytes.decode("utf-8", errors="replace"),
            encoding="utf-8",
            size_bytes=len(content_bytes),
        )

    def _ensure_snapshot(self, repo_source: RepoSource) -> GitHubSnapshotState:
        state = self._snapshot_cache.get(repo_source.id)
        if state is not None:
            return state

        self.snapshot(repo_source)
        return self._snapshot_cache[repo_source.id]

    def _parse_reference(self, repo_source: RepoSource) -> GitHubRepoReference:
        parsed = urlparse(repo_source.canonical_git_url)
        hostname = (parsed.hostname or "").lower()
        if hostname != "github.com":
            raise RepoReadUnsupportedHostError(
                "The current repo-read implementation only supports GitHub-hosted repositories.",
                details={"canonical_git_url": repo_source.canonical_git_url},
            )

        segments = [segment for segment in parsed.path.split("/") if segment]
        if len(segments) < 2:
            raise RepoReadError(
                "The repository URL could not be converted into a GitHub repository reference.",
                details={"canonical_git_url": repo_source.canonical_git_url},
            )

        owner = segments[0]
        repo = segments[1].removesuffix(".git")
        return GitHubRepoReference(owner=owner, repo=repo)

    def _get_json(self, url: str) -> dict[str, object]:
        request = Request(
            url,
            headers={
                "User-Agent": "Claw-Agent/0.1",
                "Accept": "application/vnd.github+json",
            },
            method="GET",
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                payload = response.read().decode("utf-8")
        except HTTPError as exc:
            if exc.code in {401, 403, 404}:
                raise RepoReadError(
                    "The public repository metadata could not be read.",
                    details={"url": url, "status_code": exc.code},
                ) from exc
            raise
        except TimeoutError as exc:
            raise RepoReadError(
                "Reading public repository metadata timed out.",
                details={"url": url},
            ) from exc
        except URLError as exc:
            raise RepoReadError(
                "The public repository metadata could not be reached.",
                details={"url": url},
            ) from exc

        return json.loads(payload)

    def _normalize_path(self, path: str, *, allow_empty: bool) -> str:
        if not isinstance(path, str):
            raise RepoReadPathInvalidError(
                "Repository paths must be strings.",
                details={"path": path},
            )

        normalized = path.strip().strip("/")
        if not normalized:
            if allow_empty:
                return ""
            raise RepoReadPathInvalidError(
                "Repository file paths cannot be empty.",
                details={"path": path},
            )

        segments = [segment for segment in normalized.split("/") if segment]
        if any(segment in {".", ".."} for segment in segments):
            raise RepoReadPathInvalidError(
                "Repository paths cannot escape the repository root.",
                details={"path": path},
            )

        return "/".join(segments)

    def _find_entry(
        self,
        tree_entries: list[dict[str, object]],
        path: str,
    ) -> dict[str, object] | None:
        for entry in tree_entries:
            if str(entry.get("path")) == path:
                return entry
        return None

    def _path_exists_as_directory(
        self,
        tree_entries: list[dict[str, object]],
        path: str,
    ) -> bool:
        for entry in tree_entries:
            if str(entry.get("path")) == path and str(entry.get("type")) == "tree":
                return True
        return False

    def _as_int(self, value: object | None) -> int | None:
        if value is None:
            return None
        if isinstance(value, int):
            return value
        return int(str(value))
