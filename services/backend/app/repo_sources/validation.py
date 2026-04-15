from __future__ import annotations

from dataclasses import dataclass
import ipaddress
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from app.application.errors import ApplicationError


class RepoSourceUrlInvalidError(ApplicationError):
    status_code = 400
    code = "repo_source_url_invalid"


class RepoSourceNotPublicError(ApplicationError):
    status_code = 409
    code = "repo_source_not_public"


@dataclass(frozen=True)
class NormalizedRepoSourceUrl:
    display_git_url: str
    canonical_git_url: str


class PublicRepoUrlValidator:
    def normalize(self, git_url: str) -> NormalizedRepoSourceUrl:
        raise NotImplementedError


class HttpPublicRepoUrlValidator(PublicRepoUrlValidator):
    def __init__(self, *, timeout_seconds: float = 5.0) -> None:
        self.timeout_seconds = timeout_seconds

    def normalize(self, git_url: str) -> NormalizedRepoSourceUrl:
        normalized = self._normalize_format(git_url)
        self._assert_publicly_accessible(normalized.display_git_url)
        return normalized

    def _normalize_format(self, git_url: str) -> NormalizedRepoSourceUrl:
        cleaned = git_url.strip()
        if not cleaned:
            raise RepoSourceUrlInvalidError(
                "git_url cannot be empty.",
                details={"field": "git_url"},
            )

        if cleaned.startswith(("git@", "ssh://", "file://")):
            raise RepoSourceNotPublicError(
                "Only public HTTP(S) Git repository URLs are supported.",
                details={"git_url": cleaned},
            )

        parsed = urlparse(cleaned)
        if parsed.scheme not in {"http", "https"}:
            raise RepoSourceUrlInvalidError(
                "Only HTTP(S) Git repository URLs are supported.",
                details={"git_url": cleaned},
            )

        if parsed.username or parsed.password:
            raise RepoSourceNotPublicError(
                "Repository URLs with embedded credentials are not allowed.",
                details={"git_url": cleaned},
            )

        hostname = (parsed.hostname or "").lower()
        if not hostname:
            raise RepoSourceUrlInvalidError(
                "The repository URL is missing a hostname.",
                details={"git_url": cleaned},
            )

        if self._is_non_public_host(hostname):
            raise RepoSourceNotPublicError(
                "Only publicly reachable repository hosts are supported.",
                details={"git_url": cleaned, "host": hostname},
            )

        path_segments = [segment for segment in parsed.path.split("/") if segment]
        if len(path_segments) < 2:
            raise RepoSourceUrlInvalidError(
                "The repository URL must include at least an owner and repository name.",
                details={"git_url": cleaned},
            )

        normalized_segments = list(path_segments)
        normalized_segments[-1] = normalized_segments[-1].removesuffix(".git")
        if not normalized_segments[-1]:
            raise RepoSourceUrlInvalidError(
                "The repository name cannot be empty.",
                details={"git_url": cleaned},
            )

        normalized_path = "/".join(normalized_segments)
        base_url = f"https://{hostname}/{normalized_path}"
        return NormalizedRepoSourceUrl(
            display_git_url=base_url,
            canonical_git_url=f"{base_url}.git",
        )

    def _assert_publicly_accessible(self, display_git_url: str) -> None:
        request = Request(
            display_git_url,
            headers={"User-Agent": "Claw-Agent/0.1"},
            method="GET",
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                status = getattr(response, "status", response.getcode())
        except HTTPError as exc:
            if exc.code in {401, 403, 404}:
                raise RepoSourceNotPublicError(
                    "The repository is not publicly accessible.",
                    details={"git_url": display_git_url, "status_code": exc.code},
                ) from exc
            raise RepoSourceUrlInvalidError(
                "The repository URL could not be validated.",
                details={"git_url": display_git_url, "status_code": exc.code},
            ) from exc
        except URLError as exc:
            raise RepoSourceUrlInvalidError(
                "The repository URL could not be reached for validation.",
                details={"git_url": display_git_url},
            ) from exc

        if status >= 400:
            raise RepoSourceNotPublicError(
                "The repository is not publicly accessible.",
                details={"git_url": display_git_url, "status_code": status},
            )

    def _is_non_public_host(self, hostname: str) -> bool:
        if hostname in {"localhost", "127.0.0.1", "::1"}:
            return True

        try:
            address = ipaddress.ip_address(hostname)
        except ValueError:
            return False

        return any(
            (
                address.is_private,
                address.is_loopback,
                address.is_link_local,
                address.is_multicast,
                address.is_reserved,
            )
        )
