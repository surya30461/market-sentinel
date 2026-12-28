#!/usr/bin/env python3
"""Check that the repository setup is complete and consistent.

Usage: python3 scripts/verify_setup.py
Exits 1 if any check fails. Needs Git and Python 3.11+; standard library only.
It cannot show that Claude Code or Codex loaded the agents; see README.md.
"""

from __future__ import annotations

import json
import re
import shutil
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
    "docs/reviews/TEMPLATE.md", ".claude/hooks/block_env_access.py",
    *(f"docs/{name}.md" for name in DOCS),
]
SECTIONS = (
    "Mission", "Responsibilities", "Rules", "Boundaries", "Handoffs", "Acceptance criteria",
)
RULE_FAMILIES = ("FS", "DI", "ML", "SEC", "TEST", "COST", "WR")
WORKING_RULES = [f"WR-{n}" for n in range(1, 6)]
# Each agent's Claude Code tools. Changing this list is a security review trigger.
EXPECTED_TOOLS = {
    "ms-planner": "Read, Grep, Glob, Edit, Write, WebSearch, WebFetch",
    "ms-data": "Read, Grep, Glob, Edit, Write, Bash, WebSearch, WebFetch",
    "ms-ml": "Read, Grep, Glob, Edit, Write, Bash",
    "ms-risk": "Read, Grep, Glob, Edit, Write, Bash",
    "ms-builder": "Read, Grep, Glob, Edit, Write, Bash",
    "ms-reviewer": "Read, Grep, Glob, Bash",
    "ms-tester": "Read, Grep, Glob, Edit, Write, Bash",
    "ms-security": "Read, Grep, Glob, Bash, WebSearch, WebFetch",
}
# The reviewed permission baseline. Every entry must stay in .claude/settings.json;
# adding entries is fine, removing one fails verification.
CLAUDE_ASKS = [
    *(f"Bash(git {c})" for c in (
        "commit *", "push *", "push", "merge *", "rebase *", "reset --hard *",
        "branch -d *", "branch -D *", "branch --delete *", "tag -d *", "tag --delete *",
        "clean *", "filter-branch *", "filter-repo *", "update-ref *", "config alias.*",
        "clone *",
    )),
    "Bash(gh pr merge *)", "Bash(gh pr create *)", "Bash(gh repo *)", "Bash(gh api *)",
    "Bash(pip install *)", "Bash(pip3 install *)", "Bash(python -m pip install *)",
    "Bash(python3 -m pip install *)", "Bash(pip download *)", "Bash(pipx install *)",
    "Bash(uv add *)", "Bash(uv pip install *)", "Bash(uv pip sync *)", "Bash(uv sync *)",
    "Bash(uv sync)", "Bash(uv tool install *)", "Bash(uvx *)", "Bash(poetry add *)",
    "Bash(poetry install *)", "Bash(npm install *)", "Bash(npm install)", "Bash(npm i *)",
    "Bash(npm ci *)", "Bash(npx *)", "Bash(pnpm add *)", "Bash(pnpm install *)",
    "Bash(pnpm install)", "Bash(pnpm i *)", "Bash(yarn)", "Bash(yarn add *)",
    "Bash(yarn install *)", "Bash(bun *)", "Bash(conda install *)", "Bash(brew install *)",
    "Bash(curl *)", "Bash(wget *)",
    "Bash(.venv/bin/python -m pip install *)",
    "Bash(.venv/bin/python3 -m pip install *)",
    "Bash(.venv/bin/pip install *)",
    "Bash(.venv/bin/pip3 install *)",
    "Bash(*/bin/python* -m pip install *)",
    "Bash(*/bin/pip* install *)",
]
CLAUDE_DENIES = [
    "Read(.env)", "Read(.env.*)", "Read(**/.env)", "Read(**/.env.*)", "Read(**/*.env)",
    "Read(**/.envrc)",
    *(f"Bash(git push {c})" for c in (
        "--force *", "-f *", "* --force", "* --force *", "* -f", "* -f *",
        "* --force-with-lease*",
    )),
]
# Command -> Codex decision. Checked with `codex execpolicy check` when Codex is installed.
CODEX_DECISIONS = {
    "git commit -m x": "prompt", "git push origin main": "prompt",
    "git push --force": "forbidden", "git branch -D x": "prompt", "git tag -d x": "prompt",
    "git clean -fdx": "prompt", "git clone u": "prompt", "gh api x": "prompt",
    "gh pr merge 1": "prompt", "pip install x": "prompt", "python3 -m pip install x": "prompt",
    "uv add x": "prompt", "uv pip sync r": "prompt", "npm i x": "prompt", "npx x": "prompt",
    "pipx install x": "prompt", "yarn": "prompt", "curl u": "prompt", "wget u": "prompt",
    "git reset --hard x": "prompt", "gh repo delete x": "prompt", "gh pr create": "prompt",
    "uv pip install x": "prompt", "pip download x": "prompt", "conda install x": "prompt",
    "git status": "none",
}
ENV_HOOK = ".claude/hooks/block_env_access.py"
ENV_HOOK_CASES = [  # (tool, input, should the hook block it?)
    ("Bash", {"command": "cat .env"}, True),
    ("Bash", {"command": "cat .ENV"}, True),
    ("Bash", {"command": "grep KEY config/.env.local"}, True),
    ("Bash", {"command": "head prod.env"}, True),
    ("Bash", {"command": "cat .envrc"}, True),
    ("Grep", {"pattern": "KEY", "path": ".env"}, True),
    ("Glob", {"pattern": "**/.env*"}, True),
    ("Bash", {"command": "cat .env.example"}, False),
    ("Bash", {"command": "echo $HOME"}, False),
    ("Bash", {"command": 'python3 -c "import os; os.environ"'}, False),
    ("Grep", {"pattern": ".env", "path": "docs"}, False),
    ("Read", {"file_path": "/repo/.ENV"}, True),
    ("Read", {"file_path": "/repo/.env.example"}, False),
    ("Read", {"file_path": "/repo/README.md"}, False),
]
HOOK_TOOLS = {"Bash", "Read", "Grep", "Glob"}
SECRET_PATTERNS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "API key": r"\bsk-[A-Za-z0-9_-]{20,}",
    # Also matches JSON keys ("api_key": "..."), camel case (apiKey=) and URL parameters.
    "assigned secret": (
        r"(?i)\b\w*(?:api_?key|secret|token|password)['\"]?[ \t]*[=:][ \t]*['\"]?"
        r"[A-Za-z0-9_\-/+]{12,}"
    ),
    "bearer token": r"(?i)\bbearer[ \t]+[A-Za-z0-9_\-.=/+]{20,}",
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
        if not tools or {"Edit", "Write", "NotebookEdit"} & set(tools[1].split(", ")):
            errors.append(f"{name}: must not have edit tools")
    for name, expected in EXPECTED_TOOLS.items():
        tools = re.search(r"^tools: (.+)$", read(f".claude/agents/{name}.md"), re.M)
        if not tools or tools[1] != expected:
            errors.append(f"{name}: tools differ from the reviewed list")
    sync = subprocess.run(
        [sys.executable, str(ROOT / "scripts/sync_agents.py"), "--check"],
        capture_output=True, text=True,
    )
    if sync.returncode:
        errors.append((sync.stdout + sync.stderr).strip())
    return errors


def check_tool_settings() -> list[str]:
    errors = []
    settings = json.loads(read(".claude/settings.json"))
    permissions = settings["permissions"]
    errors += [f"Claude Code does not ask before {r}" for r in CLAUDE_ASKS if r not in permissions["ask"]]
    errors += [f"Claude Code does not deny {r}" for r in CLAUDE_DENIES if r not in permissions["deny"]]
    if permissions.get("disableBypassPermissionsMode") != "disable":
        errors.append("Claude Code bypass-permissions mode is not disabled")
    entries = [
        (set(entry.get("matcher", "").split("|")), hook)
        for entry in settings.get("hooks", {}).get("PreToolUse", [])
        for hook in entry.get("hooks", [])
        if ENV_HOOK in hook.get("command", "")
    ]
    if not any(HOOK_TOOLS <= tools and hook.get("onFailure") == "block" for tools, hook in entries):
        errors.append(
            f"no credential hook entry covers {sorted(HOOK_TOOLS)} with onFailure: block"
        )
    codex = tomllib.loads(read(".codex/config.toml"))
    if codex.get("approval_policy") != "on-request" or codex.get("sandbox_mode") != "workspace-write":
        errors.append("Codex approval or sandbox default has changed")
    if codex.get("sandbox_workspace_write", {}).get("network_access") is not False:
        errors.append("Codex network access is not off")
    codex_bin = shutil.which("codex")
    if codex_bin is None:  # Codex is optional under D-018; fall back to a text check
        rules = read(".codex/rules/approvals.rules")
        if 'decision = "forbidden"' not in rules or '["gh", "api"]' not in rules:
            errors.append("Codex rules lack the force-push or gh api rule")
        return errors
    for command, expected in CODEX_DECISIONS.items():
        result = subprocess.run(
            [codex_bin, "execpolicy", "check", "--rules", str(ROOT / ".codex/rules/approvals.rules"),
             *command.split()],
            capture_output=True, text=True,
        )
        try:
            decision = json.loads(result.stdout).get("decision", "none")
        except json.JSONDecodeError:
            decision = f"error: {result.stderr.strip()[:80]}"
        if decision != expected:
            errors.append(f"Codex gives {decision} for '{command}', expected {expected}")
    return errors


def check_working_rules() -> list[str]:
    agents_md = read("AGENTS.md")
    errors = [f"AGENTS.md does not define {r}" for r in WORKING_RULES if f"**{r}**" not in agents_md]
    for name in AGENTS:
        if "WR-1 to WR-5" not in read(f"agents/{name}.md"):
            errors.append(f"{name}: spec does not reference WR-1 to WR-5")
    return errors


def check_env_hook() -> list[str]:
    errors = []
    for tool, tool_input, blocked in ENV_HOOK_CASES:
        event = json.dumps({"tool_name": tool, "tool_input": tool_input})
        result = subprocess.run(
            [sys.executable, str(ROOT / ENV_HOOK)], input=event, capture_output=True, text=True,
        )
        if (result.returncode == 2) != blocked:
            errors.append(f"hook {'allowed' if blocked else 'blocked'}: {tool} {tool_input}")
    for bad in ("not json", "[]", "null", '{"tool_name": "Bash", "tool_input": "x"}'):
        result = subprocess.run(
            [sys.executable, str(ROOT / ENV_HOOK)], input=bad, capture_output=True, text=True,
        )
        if result.returncode != 2:
            errors.append(f"hook does not fail closed on input {bad!r}")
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
        ".claude/settings.local.json": True, ".env.example": False, "prod.env": True,
        ".envrc": True, "id_rsa": True, ".netrc": True, ".pypirc": True, "kaggle.json": True,
        "src/market_sentinel/data/x.py": False, "src/market_sentinel/models/x.py": False,
    }.items():
        if (git("check-ignore", "-q", "--no-index", path).returncode == 0) != ignored:
            errors.append(f"{path} should {'' if ignored else 'not '}be ignored")
    return errors


CHECKS = [
    check_required_files, check_shared_instructions, check_agents, check_tool_settings,
    check_working_rules, check_env_hook, check_rule_references, check_backlog, check_links, check_secrets, check_ignore_rules,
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
