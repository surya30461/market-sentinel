# Review: MS-013

- **Verdict:** approve. I found no blocker or major security finding. S-1 needs an owner decision before the task is marked Done. This verdict does not approve a commit.
- **Role and tool:** ms-security, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** Claude Code 2.1.358, main session in the ms-builder role (`docs/TASKS.md:37`)
- **Cross-tool review:** no. Separate session: yes; I received only the task ID.
- **Reviewed:** round 4, branch `feature/agent-orchestration`, base commit 4d72289, uncommitted.
  - Four tracked files, 226 insertions and 5 deletions: `CLAUDE.md` +89, `README.md` +55 −1, `docs/PROGRESS.md` +14 −4, `docs/TASKS.md` +68.
  - Six untracked `docs/reviews/MS-013-*.md` files.
- **Security trigger:** agent configuration and language-model prompts (`docs/WORKFLOW.md:48-50`)

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| Owner approved the plan and wider scope on 2026-12-25 | Not verified | Stated only in `docs/TASKS.md:31` and `:38`; I cannot trace it to the owner |
| `CLAUDE.md` still imports `AGENTS.md` | Met | Import unchanged; the `shared instructions` check passes |
| Routing rules for all eight agents, parallel and sequential execution, context passing, gates, failures, summary | Met | `CLAUDE.md` sections 1 to 7 |
| No rule, approval gate, agent or permission setting changes | Met | No diff in the control files listed under "Checks run" |
| `verify_setup.py` passes | Met | 11 of 11 checks passed, exit 0 |
| 10 sample prompts route as expected | Met on the author's record | `docs/TASKS.md:55-75` lists 12 prompts and discloses the prompt 3 difference; I did not rerun them |
| README explains how the agents were created, configured and orchestrated | Met | `README.md:29-72`; the control claims now state their limits |
| `docs/PROGRESS.md` is current | Met | Branch, base, date, MS-013 status and next steps are present |
| Small live read-only test, single and multiple agents, validated by `ms-tester` | Met on the author's record | `docs/TASKS.md:77-98` records five runs, one mismatch and the tester's open issues |
| No new dependency or framework | Met | Only Markdown files changed; no manifest, lockfile or endpoint was added |
| Both verdicts saved in `docs/reviews/` | Met for rounds 1 to 3 | All six files exist; the round 4 verdicts still need saving |

## Findings

**Round 3 security findings**

| Finding | Status | Evidence |
| --- | --- | --- |
| S-1 minor: README overstated the controls | Resolved | `README.md:49-52` says "common" forms and attempts, links to the known limits and warns about real keys |
| S-2 minor: live test did not follow all handoff rules | Open | Disclosed at `docs/TASKS.md:93-98`, but no owner decision is recorded; now S-1 below |
| S-3 note: live-test claims cannot be checked from the repository | Open, disclosed | `docs/TASKS.md:80` says the logs are not kept |
| S-4 note: "Can edit files: No" depends on the mode | Resolved | `README.md:45-46` |

**Findings this round** (numbering restarts)

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| minor | `docs/TASKS.md:93-98`, `CLAUDE.md:64` | **S-1: The handoff question is still undecided.** `CLAUDE.md` asks for the full handoff block, but no live run requested it, and D and E each dropped an agent caveat. On a real change, a security caveat or an unrun check could be lost before the owner decides. I rate it minor because the runs were read-only and separate reviews remain. **Fix:** record the owner's decision on read-only work, and check a full handoff on the first live change. | Handoff format, TEST-5 |
| note | `README.md:51-52`, `:109` | **S-2: The key advice conflicts.** The new text says never to keep a real key where an agent can read it. Line 109 and SEC-1 tell users to put real values in `.env` in this folder, which an agent can reach by the known bypasses. No key is needed in Phase 0 or 1, so nothing is exposed now. **Fix:** before the first real key is used, settle where keys live, and link that to MS-012 or MS-106. | SEC-1 |
| note | `CLAUDE.md:72-73` | **S-3: Instruction files are not named in the tester rule.** Settings, hooks and permissions go to `ms-tester`, while "other document changes" need only the verifier. An edit to `CLAUDE.md`, `AGENTS.md` or `agents/` changes behaviour but could be treated as a document change. Both reviews would still apply. **Fix:** add "agent instructions" to the list. | TEST-1 |
| note | `docs/TASKS.md:47-48`, `CLAUDE.md:65-66` | **S-4: The untrusted-handoff rule has no live test.** The handoff block now discloses that no agent returned a planted instruction. **Fix:** add that case before agents start reading outside sources in Phase 2. | SEC-3, WR-3 |

**Threat view**
- **Entry points:** owner prompts, repository files, and web pages read by `ms-data`, `ms-planner` and `ms-security`.
- **New trust boundary:** agent output now passes through the main session to other agents.
- **Assets:** credentials, the `main` branch and the owner's approvals.
- **Mitigations:** `CLAUDE.md:65-66` treats agent output as data, but this is instruction only. Permission prompts and GitHub branch protection remain the enforced controls. Relayed approvals still cannot be authenticated.

## Checks run

| Command | Result |
| --- | --- |
| `git status --short -uall`, `git diff HEAD`, `git diff --numstat` | Four modified and six untracked files; all changes read in full |
| `git diff --quiet HEAD --` on `AGENTS.md`, `agents`, `.claude`, `.codex`, `scripts`, `docs/WORKFLOW.md`, `docs/DECISIONS.md`, `.gitignore` and `.env.example` | Exit 0: unchanged |
| `python3 scripts/verify_setup.py` | 11 of 11 passed, exit 0 |
| `python3 scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| `git diff --check` | Clean; covers tracked files only |
| Credential-pattern `grep` of tracked and unignored untracked files | 0 matches |
| Same pattern over `git log --all -p` | 0 matches |
| Same pattern on two dummy strings | Both detected |
| `grep` of the ten changed files for email addresses, home-folder paths, URLs and session IDs | 0 matches |
| `python3 -I` scan of the same files for hidden Unicode, control characters and HTML comments | 0 matches |
| Manual read of `.claude/settings.json`, the credential hook and the agent tool lists | No agent has a tool for starting other agents; both review agents lack edit tools |
| `which gitleaks trufflehog` | Neither is installed; the credential scans are regex only |

The credential hook blocked one of my searches because its text contained a `.env`-style name. This is the false positive described in `docs/WORKFLOW.md:94-96`. I removed that term, reran the rest and read the README directly.

No dependency, licence, data source or endpoint was added, so no advisory lookup was needed.

## Not checked

- **Routing and live tests:** I did not rerun them or open the session logs, which are outside the repository.
- **Live change flow:** approval stops, review gates, failures and retries are untested, as the author states.
- **Prompt injection:** I did not try a planted instruction in a live handoff.
- **Saved verdicts:** I did not compare the six saved files with their original session output.
- **Diagram:** I read the README diagram source but did not render it.
- **Credential files:** I did not open any. The ignored-file listing showed none in the repository.
- **GitHub settings:** I did not re-check branch protection, secret scanning or Dependabot.
- **MS-012 residual risks:** I did not re-test them; this change does not touch those controls.

**Next action:** save this verdict as `docs/reviews/MS-013-security-claude-r4.md`, then ask the owner to decide S-1. The commit still needs the owner's explicit approval.
