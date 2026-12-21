#!/usr/bin/env python3
"""Generate native Claude Code and Codex agents from the specs in agents/.

Usage:
    python3 scripts/sync_agents.py           write the generated files
    python3 scripts/sync_agents.py --check   exit 1 if any file is out of date

Standard library only. Developer tooling, not application code.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "agents"
NOTICE = "Generated from agents/{name}.md by scripts/sync_agents.py. Do not edit."
FIELDS = {"name", "description", "claude_tools"}


def parse_spec(path: Path) -> tuple[dict[str, str], str]:
    """Return the front matter and body of a spec file."""
    text = path.read_text(encoding="utf-8")
    try:
        opening, header, body = text.split("---\n", 2)
    except ValueError:
        raise SystemExit(f"{path}: missing front matter") from None
    if opening:
        raise SystemExit(f"{path}: front matter must start on line 1")
    meta = {}
    for line in header.splitlines():
        key, separator, value = line.partition(": ")
        if not separator:
            raise SystemExit(f"{path}: bad front matter line: {line!r}")
        meta[key] = value.strip()
    if set(meta) != FIELDS:
        raise SystemExit(f"{path}: front matter must have exactly {sorted(FIELDS)}")
    if meta["name"] != path.stem:
        raise SystemExit(f"{path}: name does not match the file name")
    if "'''" in body:
        raise SystemExit(f"{path}: body may not contain three single quotes")
    return meta, body.strip() + "\n"


def render(meta: dict[str, str], body: str) -> dict[Path, str]:
    """Return the generated files for one agent."""
    name = meta["name"]
    notice = NOTICE.format(name=name)
    # A JSON string is also a valid YAML and TOML basic string for this ASCII text.
    description = json.dumps(meta["description"])
    intro = "Follow the project rules in AGENTS.md; they override this role on conflict.\n"
    claude = (
        f"---\nname: {name}\ndescription: {description}\n"
        f"tools: {meta['claude_tools']}\nmodel: inherit\n---\n\n"
        f"<!-- {notice} -->\n\n{intro}\n{body}"
    )
    codex = (
        f"# {notice}\nname = {json.dumps(name)}\ndescription = {description}\n"
        f"developer_instructions = '''\n{intro}\n{body}'''\n"
    )
    return {
        ROOT / ".claude" / "agents" / f"{name}.md": claude,
        ROOT / ".codex" / "agents" / f"{name}.toml": codex,
    }


def main() -> int:
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        print(__doc__)
        return 2
    expected: dict[Path, str] = {}
    for spec in sorted(SPECS.glob("ms-*.md")):
        expected.update(render(*parse_spec(spec)))
    problems = []
    for path, content in expected.items():
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        problems.append(f"out of date: {path.relative_to(ROOT)}")
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    for pattern in (".claude/agents/ms-*.md", ".codex/agents/ms-*.toml"):
        for path in ROOT.glob(pattern):
            if path not in expected:
                problems.append(f"no matching spec: {path.relative_to(ROOT)}")
    if check:
        print("\n".join(problems) or f"{len(expected)} generated files are current")
        return 1 if problems else 0
    print(f"{len(expected)} files generated, {len(problems)} changed or flagged")
    print("\n".join(problems))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
