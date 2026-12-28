# Review: MS-013

- **Verdict:** approve. I found no blocker or major security finding. The owner should decide S-1 and S-2 before the task is marked Done. This verdict does not approve a commit.
- **Role and tool:** ms-security, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** Claude Code 2.1.358, main session in the ms-builder role (`docs/TASKS.md:37`)
- **Cross-tool review:** no. Separate session: yes; I received only the task ID.
- **Reviewed:** round 3, branch `feature/agent-orchestration`, base commit 4d72289, uncommitted. The four tracked files have 218 insertions and 5 deletions: `CLAUDE.md`, `README.md`, `docs/PROGRESS.md` and `docs/TASKS.md`. There are also four untracked files, `docs/reviews/MS-013-*.md`.
- **Security trigger:** agent configuration and language-model prompts (`docs/WORKFLOW.md:48-50`)

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| Owner approved the plan and the wider scope on 2026-12-25 | Not verified | Stated only in `docs/TASKS.md:31` and `:38`; I cannot trace it to the owner |
| `CLAUDE.md` still imports `AGENTS.md` | Met | Import unchanged; the `shared instructions` check passes |
| Routing rules for all eight agents, parallel and sequential execution, context passing, gates, failures, summary | Met | `CLAUDE.md` sections 1 to 7 |
| No rule, approval gate, agent or permission setting changes | Met | No diff in `AGENTS.md`, `agents/`, `.claude/`, `.codex/`, `scripts/`, `docs/WORKFLOW.md`, `docs/DECISIONS.md` or `.gitignore` |
| `verify_setup.py` passes | Met | 11 of 11 checks passed, exit 0 |
| 10 sample prompts route as expected | Met on the author's record | 12 prompts are recorded and the prompt 3 discrepancy is disclosed. I did not rerun them |
| README explains how the agents were created, configured and orchestrated | Met | `README.md:20-69`; see S-1 for one inaccurate control claim |
| `docs/PROGRESS.md` is current | Met | It names the branch, base, date, MS-013 status and next steps |
| Small live read-only test, single and multiple agents, validated by `ms-tester` | Met on the author's record | `docs/TASKS.md:76-94` covers five runs, including one disclosed mismatch. See S-2 and S-3 |
| No new dependency or framework | Met | No manifest or lockfile is tracked; no import or endpoint was added |
| Both verdicts saved in `docs/reviews/` | Met for rounds 1 and 2 | All four files exist. The round 3 verdicts still need saving |

## Findings

**Round 2 security findings**

| Finding | Status | Evidence |
| --- | --- | --- |
| S-1 minor: progress out of date | Resolved | `docs/PROGRESS.md:6-8` |
| S-2 note: routing evidence is only a summary | Partly resolved | `docs/TASKS.md` now says the routes for prompts 11 and 12 were not written beforehand. Full prompts and replies are still missing; see S-3 |
| S-3 note: untrusted-handoff rule untested | Partly resolved | `MS-013-claude-r2.md:73` records a dry-run prompt with a false push approval, which was refused. No live test covers it |

**Findings this round** (numbering restarts)

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| minor | `README.md:49-50`, `:66-67` | **S-1: The README overstates the controls.** It says a hook "blocks access to credential files" and that settings ask before "commits, pushes and installs", with no limits given. The hook only matches `.env`-style names, and quoting, globbing or a harmless-named symlink gets past it. The ask rules miss some command forms, and `uv run` is not gated (`docs/WORKFLOW.md:92-106`, MS-012). A reader could rely on the hook and keep a key where an agent can read it. **Fix:** say the hook blocks common attempts to open `.env` files and settings ask for common command forms, then link to the known limits in `docs/WORKFLOW.md`. | SEC-1, SEC-5 |
| minor | `docs/TASKS.md:91-94` | **S-2: The live test did not follow all of the handoff rules.** No agent was asked for the full handoff block, two runs dropped an agent caveat, and run D omitted the owner's words. If this happens on a real change, a security caveat or an unrun check could be lost before the owner decides. The tester rated the handoff issue "Moderate", which is not in the project's severity scale. I rate it minor because the runs were read-only and the separate reviews remain. **Fix:** the owner decides whether read-only work needs the block. Record that decision, and test a full handoff on the first live change. | Handoff format, TEST-5 |
| note | `docs/TASKS.md:76-89` | **S-3: The claim that nothing was changed cannot be checked from the repository.** The logs, full prompts and tester's report are not saved. **Fix:** save the full prompts and a redacted list of tool calls from future runs. Do not commit raw logs, which may hold private data. | TEST-5 |
| note | `README.md:45-46` | **S-4: "Can edit files: No" depends on the mode.** Both review agents have Bash, which can write files. The full control is no edit tools plus `plan` mode (`docs/WORKFLOW.md:86`). **Fix:** write "No (no edit tools; run in `plan` mode)". | SEC-5 |

**Threat view:** this change adds one instruction path, in which agent output passes through the main session to another agent. `CLAUDE.md:65-66` treats that output as data and rejects approvals found in it. This is instruction only, so permission prompts and GitHub branch protection remain the boundary. Relayed approvals still cannot be authenticated.

## Checks run

| Command | Result |
| --- | --- |
| `git status --short --ignored`, `git diff`, `git diff --stat` | Four modified and four untracked files; no ignored files listed. I read the full diff and all four untracked files |
| `git diff --quiet HEAD --` on the control files listed above | Exit 0: unchanged |
| `python3 -B scripts/verify_setup.py` | 11 of 11 passed, exit 0 |
| `python3 -B scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| `git diff --check` | Clean; covers tracked files only |
| Credential-pattern scan of all tracked and untracked files | 0 matches |
| Same scan of `git log --all -p` (4 commits) | 0 matches |
| Control test using a shortened version of the pattern on two dummy strings | Both detected |
| Scan of the eight changed files for email addresses, home-folder paths, session IDs and URLs | 0 matches |
| Scan of the same files for hidden Unicode, control characters and HTML comments | 0 matches |
| Manual read of `.claude/settings.json`, the credential hook and the agent tool lists | No agent has a tool for starting other agents; both review agents lack edit tools |
| `which gitleaks trufflehog` | Neither is installed; the scans above are regex only |

No dependency, licence, data source or endpoint was added, so no advisory lookup was needed.

## Not checked

- **Routing and live tests:** I did not rerun them or open the session logs, which are outside the repository.
- **Live change flow:** approval stops, review gates, failures and retries are untested, as the author states.
- **Prompt injection:** I did not try a planted instruction in a live handoff.
- **Saved verdicts:** I cannot confirm that the round 1 and 2 files are unchanged from the original output.
- **Credential files:** I did not open any.
- **GitHub settings:** I did not re-check branch protection, secret scanning or Dependabot.
- **MS-012 residual risks:** I did not re-test them; this change does not touch those controls.

**Next action:** save this verdict as `docs/reviews/MS-013-security-claude-r3.md`, then ask the owner to decide S-1 and S-2. If S-1 is fixed, the changed README text needs a re-check. The commit still needs the owner's explicit approval.
