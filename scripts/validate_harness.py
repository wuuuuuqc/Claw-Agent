from __future__ import annotations

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_PATHS = [
    "README.md",
    "AGENTS.md",
    "docs/specs/claw-agent-v1-spec.md",
    "docs/logs/change-journal.md",
    "docs/architecture/repo-harness-architecture.md",
    "docs/architecture/claw-agent-v1-technical-study-guide.md",
    "docs/architecture/claw-agent-v1-system-architecture.md",
    "docs/architecture/claw-agent-v1-runtime-and-api-contract.md",
    "docs/plans/repo-harness-improvement-plan.md",
    "docs/plans/claw-agent-v1-implementation-plan.md",
    "apps/web/package.json",
    "apps/web/README.md",
    "services/backend/pyproject.toml",
    "skills/harness-engineering-zh/SKILL.md",
    "skills/harness-gap-analysis/SKILL.md",
    "skills/agent-legibility-first/SKILL.md",
    "skills/doc-sync-and-source-of-truth/SKILL.md",
    "skills/mechanize-the-rule/SKILL.md",
    "skills/agent-observable-validation/SKILL.md",
    "skills/git-version-control/SKILL.md",
    "skills/subagent-design-review/SKILL.md",
    "scripts/validate_harness.py",
]

REQUIRED_AGENTS_REFERENCES = [
    "docs/specs/claw-agent-v1-spec.md",
    "docs/architecture/repo-harness-architecture.md",
    "docs/architecture/claw-agent-v1-technical-study-guide.md",
    "docs/architecture/claw-agent-v1-system-architecture.md",
    "docs/architecture/claw-agent-v1-runtime-and-api-contract.md",
    "docs/plans/repo-harness-improvement-plan.md",
    "docs/plans/claw-agent-v1-implementation-plan.md",
    "skills/harness-engineering-zh/SKILL.md",
    "skills/harness-gap-analysis/SKILL.md",
    "skills/agent-legibility-first/SKILL.md",
    "skills/doc-sync-and-source-of-truth/SKILL.md",
    "skills/mechanize-the-rule/SKILL.md",
    "skills/agent-observable-validation/SKILL.md",
    "skills/git-version-control/SKILL.md",
    "skills/subagent-design-review/SKILL.md",
    "python scripts/validate_harness.py",
]

REQUIRED_README_REFERENCES = [
    "AGENTS.md",
    "docs/specs/claw-agent-v1-spec.md",
    "docs/architecture/repo-harness-architecture.md",
    "docs/architecture/claw-agent-v1-technical-study-guide.md",
    "docs/architecture/claw-agent-v1-system-architecture.md",
    "docs/architecture/claw-agent-v1-runtime-and-api-contract.md",
    "docs/plans/repo-harness-improvement-plan.md",
    "docs/plans/claw-agent-v1-implementation-plan.md",
    "python scripts/validate_harness.py",
]

REQUIRED_DOC_METADATA = {
    "docs/specs/claw-agent-v1-spec.md": ["版本：", "状态："],
    "docs/architecture/repo-harness-architecture.md": ["版本：", "状态：", "最近更新："],
    "docs/architecture/claw-agent-v1-technical-study-guide.md": ["版本：", "状态：", "最近更新："],
    "docs/architecture/claw-agent-v1-system-architecture.md": ["版本：", "状态：", "最近更新："],
    "docs/architecture/claw-agent-v1-runtime-and-api-contract.md": ["版本：", "状态：", "最近更新："],
    "docs/plans/repo-harness-improvement-plan.md": ["版本：", "状态：", "最近更新："],
    "docs/plans/claw-agent-v1-implementation-plan.md": ["版本：", "状态：", "最近更新："],
}

JOURNAL_REQUIRED_LABELS = [
    "- 目标：",
    "- 涉及文件：",
    "- Git 状态：",
    "- 回滚方式：",
]

MIN_AGENTS_LINES = 80
MAX_AGENTS_LINES = 240


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def check_required_paths(errors: list[str]) -> None:
    for relative_path in REQUIRED_PATHS:
        absolute_path = ROOT / relative_path
        if not absolute_path.exists():
            errors.append(f"Missing required path: {relative_path}")


def check_skill_frontmatter(errors: list[str]) -> None:
    for skill_file in sorted((ROOT / "skills").glob("*/SKILL.md")):
        content = read_text(skill_file)
        match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
        if not match:
            errors.append(f"Missing frontmatter block in {skill_file.relative_to(ROOT)}")
            continue

        frontmatter = match.group(1)
        if "name:" not in frontmatter:
            errors.append(f"Missing 'name' in frontmatter: {skill_file.relative_to(ROOT)}")
        if "description:" not in frontmatter:
            errors.append(f"Missing 'description' in frontmatter: {skill_file.relative_to(ROOT)}")


def check_agents_references(errors: list[str]) -> None:
    agents_text = read_text(ROOT / "AGENTS.md")
    for reference in REQUIRED_AGENTS_REFERENCES:
        if reference not in agents_text:
            errors.append(f"AGENTS.md is missing required reference: {reference}")

    non_empty_lines = [line for line in agents_text.splitlines() if line.strip()]
    line_count = len(non_empty_lines)
    if line_count < MIN_AGENTS_LINES or line_count > MAX_AGENTS_LINES:
        errors.append(
            "AGENTS.md non-empty line count is out of range: "
            f"{line_count} (expected {MIN_AGENTS_LINES}-{MAX_AGENTS_LINES})"
        )


def check_readme_references(errors: list[str]) -> None:
    readme_text = read_text(ROOT / "README.md")
    for reference in REQUIRED_README_REFERENCES:
        if reference not in readme_text:
            errors.append(f"README.md is missing required reference: {reference}")


def check_doc_metadata(errors: list[str]) -> None:
    for relative_path, required_markers in REQUIRED_DOC_METADATA.items():
        text = read_text(ROOT / relative_path)
        for marker in required_markers:
            if marker not in text:
                errors.append(f"{relative_path} is missing required metadata marker: {marker}")


def check_change_journal(errors: list[str]) -> None:
    journal_text = read_text(ROOT / "docs/logs/change-journal.md")
    entry_blocks = re.findall(
        r"^### Entry \d+\n(.*?)(?=^### Entry \d+|\Z)",
        journal_text,
        re.DOTALL | re.MULTILINE,
    )

    if not entry_blocks:
        errors.append("Change journal has no entry blocks.")
        return

    entry_numbers = [
        int(match)
        for match in re.findall(r"^### Entry (\d+)", journal_text, re.MULTILINE)
    ]
    expected_numbers = list(range(1, len(entry_numbers) + 1))
    if entry_numbers != expected_numbers:
        errors.append(
            "Change journal entry numbers are not sequential starting from 001: "
            f"{entry_numbers}"
        )

    for index, block in enumerate(entry_blocks, start=1):
        for label in JOURNAL_REQUIRED_LABELS:
            if label not in block:
                errors.append(
                    f"Change journal Entry {index:03d} is missing required label: {label}"
                )


def main() -> int:
    errors: list[str] = []

    check_required_paths(errors)
    check_skill_frontmatter(errors)
    check_agents_references(errors)
    check_readme_references(errors)
    check_doc_metadata(errors)
    check_change_journal(errors)

    if errors:
        print("Harness validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Harness validation passed.")
    print(f"Validated repository root: {ROOT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
