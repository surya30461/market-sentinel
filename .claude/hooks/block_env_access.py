#!/usr/bin/env python3
"""Claude Code PreToolUse hook: refuse access to .env files (SEC-1).

A second layer behind the Read deny rules in .claude/settings.json. Any Bash
command, Read path, or Grep or Glob path that names a .env file, in any letter
case, is blocked. `.env.example` is the one exception. Quoting or globbing can
get past it; see docs/WORKFLOW.md.

Input: the hook event as JSON on stdin. Exit 2 blocks the call; stderr tells Claude why.
Standard library only. Tested by check_env_hook in scripts/verify_setup.py.
"""

from __future__ import annotations

import json
import re
import sys

# A name that starts with ".env" at a path or word boundary: .env, .env.local, .envrc,
# config/.env, prod.env. Not os.environ or process.env, which follow a word character.
# Case-insensitive, because macOS file systems are: ".ENV" opens ".env".
ENV_NAME = re.compile(r"(?:(?<![\w.])|(?<=/))((?:[\w-]+)?\.env[\w.-]*)", re.IGNORECASE)
ALLOWED = {".env.example"}


def env_names(text: str) -> list[str]:
    names = []
    for match in ENV_NAME.finditer(text):
        name = match.group(1).rstrip(".")
        base = name.rsplit("/", 1)[-1].lower()
        if base in ALLOWED:
            continue
        # "prod.env" counts; "foo.environment" or "x.envoy" does not. Known false
        # positive: "process.env" at the end of a token is blocked too.
        if base.startswith(".env") or base.endswith(".env"):
            names.append(name)
    return names


def check(event: dict) -> int:
    tool = event.get("tool_name", "")
    args = event.get("tool_input", {}) or {}
    if tool == "Bash":
        text = str(args.get("command", ""))
    elif tool == "Read":  # covers case variants such as .ENV that deny rules may miss
        text = str(args.get("file_path", ""))
    elif tool == "Grep":  # the search pattern is text, not a file; check only where it looks
        text = " ".join(str(args.get(key, "")) for key in ("path", "glob"))
    elif tool == "Glob":
        text = " ".join(str(args.get(key, "")) for key in ("path", "pattern"))
    else:
        return 0
    found = env_names(text)
    if found:
        print(
            f"Blocked by SEC-1: this {tool} call names {', '.join(sorted(set(found)))}. "
            "Never read or print credentials; only .env.example may be opened.",
            file=sys.stderr,
        )
        return 2
    return 0


def main() -> int:
    try:
        return check(json.load(sys.stdin))
    except Exception:  # unreadable or unexpected input: fail closed
        print("Blocked: the credential hook could not read its input.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
