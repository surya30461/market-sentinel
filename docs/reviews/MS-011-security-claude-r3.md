**Verdict: approve.** F-1, F-2, N2, N3 and N4 are all resolved. Nothing new reaches minor severity, and no credential appears in the four files I reviewed. A few notes remain for you to fix or accept. I edited no project files and read no credential files.

# Review: MS-011 (ms-security re-check, round 3: fixes made after `MS-011-security-claude-r2.md`)

- **Verdict:** approve. F-1, F-2, N2, N3 and N4 are resolved. No new blocker, major or minor finding. Four notes are below.
- **Role and tool:** ms-security, in Claude Code (Opus 5.5), `plan` mode, read-only. The Claude Code version comes from the MS-003 record; I did not check it.
- **Author tool:** Claude Code (not confirmed which agent).
- **Cross-tool review:** no. Separate session: I can't tell from inside the session.
- **Reviewed:** branch `docs/phase0-review`, uncommitted, base `main` at 2d9bada. In scope: `.claude/hooks/block_env_access.py` (untracked), `.claude/settings.json`, `scripts/verify_setup.py`, `.codex/rules/approvals.rules`. Diff for the three tracked files: +303/−12. I also checked `docs/WORKFLOW.md` and `docs/PROGRESS.md` for F-2. `approvals.rules` was last changed at 17:04:46, before my round-2 verdict (17:14:51), so it has not changed since I last reviewed it. The hook, settings and verifier were changed at 17:15:38–17:15:52.

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| F-1 / N2a: the verifier fails if the hook matcher is narrowed | **Met** | `verify_setup.py:185-192` now splits the matcher on `\|` and needs all four of `HOOK_TOOLS = {Bash, Read, Grep, Glob}`. I changed the settings in memory and the check failed in every case: matcher `Bash`, matcher `Bash\|Grep\|Glob`, matcher `Bash\|Read`, hooks removed, `onFailure` removed, `onFailure` set to `continue`. |
| N2b: every Codex rule has a test command | **Met** | `CODEX_DECISIONS` now has 26 cases. I removed each of the 18 `prefix_rule` blocks in turn from a scratch copy, and the verifier's cases caught every removal (18 of 18). |
| N2c: check without Codex installed | Partly met; accepted under D-018 | The fallback (`verify_setup.py:201-205`) still checks only the force-push and `gh api` text. Codex is optional and is installed here, so the full check ran. Recorded as note R-1. |
| N3: the hook blocks on any unexpected input | **Met** | `hook:63-68` catches every `Exception` and returns 2. I ran it on: not JSON, empty input, `[]`, `null`, `42`, `"str"`, a string `tool_input`, and a list `tool_input`. All returned 2. `verify_setup.py:239-244` now tests four of these. |
| N4: case gap for the Read tool | **Met in code and config; runtime not verified** | The matcher includes `Read` (`settings.json:81`), and the hook checks `file_path` with `re.IGNORECASE` (`hook:44-45`). The verifier cases pass: a Read of `/repo/.ENV` is blocked, while `/repo/.env.example` and `README.md` are allowed. Harmless paths pass: `.venv/...` and `environment.md` return 0. |
| F-2: who accepted the risk is recorded correctly | **Met** | `WORKFLOW.md:99-100` now says "Residual risk reported by the MS-011 security review; **owner acceptance pending**". The heading at `PROGRESS.md:40` says the same. |
| No credential in scope | Met | A secret-pattern scan of the four files found 0 hits. The hook's stderr message shows file names only, never contents. |
| No new dependency or endpoint | Met | The hook uses only the standard library (`json`, `re`, `sys`). No URLs were added. |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| note | `scripts/verify_setup.py:201-205` | **R-1.** Without Codex installed, the verifier falls back to a text check that covers only 2 of the 18 Codex rules. Removing any other rule would pass on a machine without Codex. This is acceptable while Codex is optional (D-018). | SEC-5 |
| note | `scripts/verify_setup.py:191-193` | **R-2.** The matcher check and the `onFailure` check each use `any(...)` on their own. Two separate hook entries could pass together while neither is complete: one covering all four tools without `onFailure`, and a narrower one with `"block"`. Not plausible at the current size. A fix is to require both conditions on the same entry. | SEC-1 |
| note | `.claude/hooks/block_env_access.py:2-6`; `verify_setup.py:194` | **R-3.** The docstring still says the deny rules cover the file tools and that the hook "closes the shell route". The error text still says "shell credential hook". Both are out of date now that the hook also covers Read. Wording only. | — |
| note | `.claude/settings.json:81` | **R-4.** New trade-off: every Read call now starts `python3`. If `python3` is missing or broken, `onFailure: block` stops every Read (fails closed). That costs availability, not security. Also, a Read with `tool_input: null` returns 0, which is harmless because there is no path to read. A symlink with a harmless name pointing at `.env` still gets past both the hook and the deny rules. Making the link needs a Bash call that names `.env`, which only works through the quoting bypass already documented (residual risk, owner acceptance pending). | SEC-1 |

Still open from earlier rounds (unchanged, not re-raised): `uv run` has no rule (MS-101); `git -C` and `git config --global alias.*` are not gated; the `+refspec` force-push form asks but is not denied; there is no Edit or Write deny for `.env`; secret-regex gaps and the history scan are left to MS-104.

## Checks run

| Command | Result |
| --- | --- |
| `git status --short`; `git diff --stat` on the 3 tracked files; `stat` modification times | Hook, settings and verifier changed after round 2; `approvals.rules` did not |
| `python3 -B scripts/verify_setup.py` | 11 of 11 checks passed, exit 0 (Codex 0.177.4 present, so the `execpolicy` check ran) |
| `python3 -B scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| In-memory test of `check_tool_settings` with 7 hook-setting changes (`/tmp/ms_mut.py`) | All 7 fail as they should; the unchanged settings pass |
| Each of the 18 Codex rules removed in turn, then `codex execpolicy check` on the 26 `CODEX_DECISIONS` cases (`/tmp/ms_codex_mut/`) | 18 of 18 removals caught |
| Hook run directly with `python3 -B -I` on 12 inputs that do not name credential files | 8 malformed inputs returned 2; 4 harmless or empty Read inputs returned 0 |
| A first hook run whose command line included `.env`-style test strings | **Blocked live by the project PreToolUse hook** ("Blocked by SEC-1: this Bash call names …"). This is runtime proof that the hook is registered and blocks Bash calls. I did not work around it, so the case-variant Read inputs were checked only through verify_setup's cases and by reading the code. |
| Secret-pattern `grep` of the 4 files in scope (no values printed) | 0 hits |
| `grep` of WORKFLOW.md and PROGRESS.md for the acceptance wording | Corrected (F-2) |

## Not checked

- `.env` or any `.env.*` file: I did not read them or check whether they exist.
- Whether the Read hook and the Read deny rules block a real `Read` of a differently cased `.env` at runtime. Testing that would mean trying to read the credential file. The Bash route is now proven live (see above); the Read route is not.
- How Claude Code handles a hook timeout under `onFailure` for Read calls. I relied on the docs check from round 2.
- `docs/PROGRESS.md:38` refers to `MS-011-security-claude-r3.md`, which does not exist yet. This verdict is meant to become that file. I did not write it, because I can't edit files.
- GitHub settings (MS-006), the owner's acceptance of the residual risks, and how the review sessions were started.
- Side effects: scratch scripts and 18 rule copies remain in `/tmp/ms_mut.py` and `/tmp/ms_codex_mut/`, outside the repository and safe to delete. Running with `-B` meant no `__pycache__` was written.
