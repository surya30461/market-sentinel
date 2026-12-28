# Review: MS-013

- **Verdict:** approve. I found no open blocker or major finding. The one minor finding (S-1) must be fixed or decided by the owner before the task is marked Done.
- **Role and tool:** ms-security, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** Claude Code 2.1.358, main session in the ms-builder role (`docs/TASKS.md:37`)
- **Cross-tool review:** no. Separate session: yes; I received only the task ID.
- **Reviewed:** round 2, branch `feature/agent-orchestration`, base commit 4d72289, uncommitted. `CLAUDE.md` +89, `docs/TASKS.md` +40; 129 insertions, 0 deletions. Two untracked files: `docs/reviews/MS-013-claude.md` and `docs/reviews/MS-013-security-claude.md`.
- **Security trigger:** agent configuration and language-model prompts (`docs/WORKFLOW.md:48-50`)

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| Owner approved the plan on 2026-12-25 | Not verified | Stated only in `docs/TASKS.md`; I cannot trace it to the owner |
| `CLAUDE.md` still imports `AGENTS.md` | Met | The import is unchanged; the `shared instructions` check passes |
| Routing rules for all eight agents | Met | One row per agent in section 1, consistent with the ownership table in `AGENTS.md` |
| Parallel and sequential execution, context passing, completion gates, failure handling, final summary | Met | `CLAUDE.md` sections 2, 4, 5, 6 and 7 |
| No rule, approval gate, agent or permission setting changes | Met | No diff in `AGENTS.md`, `agents/`, `.claude/`, `.codex/`, `scripts/`, `docs/WORKFLOW.md` or `docs/DECISIONS.md` |
| `verify_setup.py` passes | Met | 11 of 11 checks passed, exit 0 |
| 10 sample prompts route as expected | Met on the author's record; not reproduced | `docs/TASKS.md:51-70` lists 12 prompts with expected and observed routes. See S-2 for its limits. |
| Both verdicts saved in `docs/reviews/` | Met for round 1 | Both files exist. The round 2 verdicts still have to be saved. |

## Findings

**Round 1 security findings**

| Finding | Status | Evidence |
| --- | --- | --- |
| F-1 major: no routing evidence | Resolved | The handoff block and table now cover an FS-1 refusal, an exposed key, a phase that has not started and a denied call |
| F-2 minor: gates 3 and 4 missing from the stop list | Resolved | `CLAUDE.md:80` now covers every approval gate, and section 3 says plan approval never covers a gate |
| F-3 minor: handoffs not treated as untrusted | Resolved | `CLAUDE.md:65-66` treats agent output as data and rejects approvals or new instructions found in it |
| F-4 note: relayed approvals cannot be authenticated | Still true | Inherent to the design. Permission prompts and GitHub branch protection remain the boundary. |
| F-5 note: re-check scope unclear | Resolved | `CLAUDE.md:77-79` requires a changed-file list and a review of the whole change |
| F-6 note: `docs/PROGRESS.md` out of date | Open | Now S-1 |

**Findings this round**

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| minor | `docs/PROGRESS.md:6-8` | **S-1: Progress is still out of date.** It names branch `docs/phase0-review` and does not mention MS-013, so a new session would report the wrong state. The author disclosed this as outside the approved files. **Fix:** ask the owner to approve updating the file, or to defer it explicitly. | Definition of done, WR-4 |
| note | `docs/TASKS.md:51-70` | **S-2: The routing evidence is a summary.** Prompts are shortened, and the full command and raw replies are not saved, so nobody can repeat the run exactly. The record says expected routes were written in advance only for prompts 1 to 10. Prompts 11 and 12, the exposed key and the denied call, lack that statement. **Fix:** state when those two were written, and keep full prompts and replies in future runs. | TEST-5 |
| note | `CLAUDE.md:65-66` | **S-3: The F-3 fix is untested.** No sample prompt has an agent return a planted instruction or a false approval. The rule is clear, but it is instruction only. **Fix:** add this case to the next routing run. | SEC-3, WR-3 |

**Security strengths**
- No agent's tool list includes a tool for starting other agents.
- Denied calls may not be retried another way or through another agent.
- An author cannot overrule a review finding (`CLAUDE.md:89-90`).
- Settings, hook and permission changes now require `ms-tester` (`CLAUDE.md:72-73`).

## Checks run

| Command | Result |
| --- | --- |
| `git status --short`, `git diff`, `git diff --stat` | Two modified and two untracked files; all four read in full |
| `git diff --stat HEAD --` on the control files, plus `.gitignore`, `.env.example` and `docs/PROGRESS.md` | No output: unchanged |
| `python3 scripts/verify_setup.py` | 11 of 11 passed, exit 0 |
| `python3 scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| `git diff --check` | Clean, exit 0; covers tracked files only |
| Secret-pattern scan of added lines and all four changed files | 0 matches |
| Same scan of added lines in `git log --all -p` | 0 matches; regex only |
| Scan of the four files for URLs, email addresses, home-folder paths, non-ASCII characters and HTML comments | 0 matches, so no hidden Unicode or comment instructions and no new endpoints |
| Manual read of `.claude/settings.json`, `verify_setup.py`, `sync_agents.py` and the agent tool lists | Consistent with the reviewed baseline |
| `which gitleaks trufflehog` | Neither is installed |

No dependency, licence, data source or network endpoint was added, so no advisory lookup was needed.

## Not checked

- **Routing dry run:** I did not repeat it. My role limits shell commands to reading and scanning, so I relied on the author's table.
- **Live dispatch:** no agent was started through the new routing, by the author or by me.
- **Skip clause:** this `--agent` session did load the orchestration section and followed the instruction to skip it. I did not test other agents or subagents.
- **Round 1 files:** I cannot confirm they were saved unchanged from the original output.
- **Credential files:** I did not open them. The ignored-file listing showed none in the repository.
- **GitHub settings:** I did not re-check branch protection or secret scanning.
- **MS-012 residual risks:** not re-tested; this change does not touch those controls.

**Next action:** save this verdict as `docs/reviews/MS-013-security-claude-r2.md` and ask the owner to decide S-1. This verdict does not approve a commit; that needs the owner's explicit approval.
