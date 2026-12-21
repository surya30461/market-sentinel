#!/usr/bin/env python3
"""Check that the repository setup is complete and consistent.

Usage: python3 scripts/verify_setup.py
Exits 1 if any check fails. Needs Git and Python 3.11+; standard library only.
It cannot show that Claude Code or Codex loaded the agents; see README.md.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = [
    f"ms-{role}"
    for role in ("planner", "data", "ml", "risk", "builder", "reviewer", "tester", "security")
]
DOCS = ("ARCHITECTURE", "REQUIREMENTS", "ROADMAP", "DECISIONS", "PROGRESS", "TASKS", "WORKFLOW")
REQUIRED = [
    "AGENTS.md", "CLAUDE.md", "README.md", ".gitignore", ".env.example",
    ".claude/settings.json", ".codex/config.toml", ".codex/rules/approvals.rules",
    "docs/reviews/TEMPLATE.md",
    *(f"docs/{name}.md" for name in DOCS),
]
SECTIONS = (
    "Mission", "Responsibilities", "Rules", "Boundaries", "Handoffs", "Acceptance criteria",
)
RULE_FAMILIES = ("FS", "DI", "ML", "SEC", "TEST", "COST")
SECRET_PATTERNS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "API key": r"\bsk-[A-Za-z0-9_-]{20,}",
    "assigned secret": r"(?i)\b\w*(?:api_key|secret|token|password)[ \t]*[=:][ \t]*['\"]?[A-Za-z0-9_\-/+]{12,}",
}
CODEX_INSTRUCTION_LIMIT = 32 * 1024


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def repo_files() -> list[str]:
    """Tracked files plus untracked files that Git would add."""
    result = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return [name for name in result.stdout.split("\0") if name and (ROOT / name).is_file()]


def check_required_files() -> list[str]:
    return [f"missing {name}" for name in REQUIRED if not (ROOT / name).is_file()]


def check_shared_instructions() -> list[str]:
    errors = []
    if "@AGENTS.md" not in read("CLAUDE.md").splitlines():
        errors.append("CLAUDE.md does not import AGENTS.md")
    if len(read("AGENTS.md").encode()) > CODEX_INSTRUCTION_LIMIT:
        errors.append("AGENTS.md is over the 32 KiB default Codex limit")
    return errors


def check_agents() -> list[str]:
    errors = []
    found = sorted(path.stem for path in (ROOT / "agents").glob("*.md"))
    if found != sorted(AGENTS):
        errors.append(f"agents/ holds {found}")
    for name in AGENTS:
        spec = read(f"agents/{name}.md")
        errors += [f"{name}: no '{s}' section" for s in SECTIONS if f"\n## {s}\n" not in spec]
        codex = tomllib.loads(read(f".codex/agents/{name}.toml"))
        if set(codex) != {"name", "description", "developer_instructions"} or codex["name"] != name:
            errors.append(f"{name}: unexpected Codex fields or name")
    for name in ("ms-reviewer", "ms-security"):
        tools = re.search(r"^tools: (.+)$", read(f".claude/agents/{name}.md"), re.M)
        if not tools or {"Edit", "Write"} & set(tools[1].split(", ")):
            errors.append(f"{name}: must not have edit tools")
    sync = subprocess.run(
        [sys.executable, str(ROOT / "scripts/sync_agents.py"), "--check"],
        capture_output=True, text=True,
    )
    if sync.returncode:
        errors.append((sync.stdout + sync.stderr).strip())
    return errors


def check_tool_settings() -> list[str]:
    errors = []
    asks = json.loads(read(".claude/settings.json"))["permissions"]["ask"]
    for command in ("commit", "push"):
        if f"Bash(git {command} *)" not in asks:
            errors.append(f"Claude Code does not ask before git {command}")
    codex = tomllib.loads(read(".codex/config.toml"))
    if codex.get("approval_policy") != "on-request" or codex.get("sandbox_mode") != "workspace-write":
        errors.append("Codex approval or sandbox default has changed")
    return errors


def check_rule_references() -> list[str]:
    defined = set(re.findall(r"\*\*((?:%s)-\d+)\*\*" % "|".join(RULE_FAMILIES), read("AGENTS.md")))
    errors = []
    for name in repo_files():
        if name.endswith(".md"):
            used = set(re.findall(r"\b(?:%s)-\d+\b" % "|".join(RULE_FAMILIES), read(name)))
            errors += [f"{name}: undefined rule {rule}" for rule in sorted(used - defined)]
    return errors


def check_backlog() -> list[str]:
    tasks = read("docs/TASKS.md")
    rows = re.findall(r"^\| (MS-\d{3}) \|(.*)$", tasks, re.M)
    ids = [task for task, _ in rows]
    errors = [f"duplicate task {task}" for task in sorted({i for i in ids if ids.count(i) > 1})]
    requirements = set(re.findall(r"^\| (N?FR-\d+) \|", read("docs/REQUIREMENTS.md"), re.M))
    decisions = set(re.findall(r"^\| (D-\d{3}) \|", read("docs/DECISIONS.md"), re.M))
    for task, rest in rows:
        for needed in re.findall(r"MS-\d{3}", rest):
            if needed not in ids or ids.index(needed) >= ids.index(task):
                errors.append(f"{task}: dependency {needed} is missing or comes later")
        for ref in re.findall(r"\bN?FR-\d+\b", rest):
            if ref not in requirements:
                errors.append(f"{task}: unknown requirement {ref}")
        for ref in re.findall(r"\bD-\d{3}\b", rest):
            if ref not in decisions:
                errors.append(f"{task}: unknown decision {ref}")
    covered = set(re.findall(r"\bN?FR-\d+\b", tasks))
    return errors + [f"{ref} has no task" for ref in sorted(requirements - covered)]


def check_links() -> list[str]:
    errors = []
    for name in repo_files():
        if not name.endswith(".md"):
            continue
        for target in re.findall(r"\]\(([^)#]+)[^)]*\)", read(name)):
            if "://" not in target and not (ROOT / name).parent.joinpath(target).exists():
                errors.append(f"{name}: broken link {target}")
    return errors


def check_secrets() -> list[str]:
    errors = []
    for name in repo_files():
        path = Path(name)
        if path.name.startswith(".env") and path.name != ".env.example":
            errors.append(f"{name} would be committed")
        text = (ROOT / name).read_text(encoding="utf-8", errors="replace")
        for label, pattern in SECRET_PATTERNS.items():
            if re.search(pattern, text):
                errors.append(f"{name}: possible {label}")
    for line in read(".env.example").splitlines():
        if line and not line.startswith("#") and not re.fullmatch(r"[A-Z0-9_]+=", line):
            errors.append(".env.example contains a value")
    return errors


def check_ignore_rules() -> list[str]:
    errors = []
    for path, ignored in {
        ".env": True, ".env.local": True, "data/prices.csv": True,
        ".claude/settings.local.json": True, ".env.example": False,
        "src/market_sentinel/data/x.py": False, "src/market_sentinel/models/x.py": False,
    }.items():
        if (git("check-ignore", "-q", "--no-index", path).returncode == 0) != ignored:
            errors.append(f"{path} should {'' if ignored else 'not '}be ignored")
    return errors


CHECKS = [
    check_required_files, check_shared_instructions, check_agents, check_tool_settings,
    check_rule_references, check_backlog, check_links, check_secrets, check_ignore_rules,
]


def main() -> int:
    failed = 0
    for check in CHECKS:
        try:
            errors = check()
        except Exception as error:  # report every check, even if one cannot run
            errors = [f"{type(error).__name__}: {error}"]
        failed += bool(errors)
        print(f"{'FAIL' if errors else 'ok  '}  {check.__name__[6:].replace('_', ' ')}")
        for error in errors:
            print(f"        {error}")
    print(f"\n{len(CHECKS) - failed} of {len(CHECKS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
