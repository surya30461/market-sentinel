# Review: MS-002 (Phase 0 setup as merged into `main`) and the Phase 0 exit gate

- **Verdict:** changes-requested
- **Role and tool:** ms-reviewer, in Claude Code 2.1.354 (subagent, fresh session, read-only)
- **Author tool:** Claude Code (earlier session). Codex was not involved.
- **Cross-tool review:** no. This is **NOT cross-tool**. The owner decides whether it is enough (WORKFLOW.md, "If one tool is unavailable").
- **Reviewed:** `main` at 2d9bada (merge of PR #1, `setup/agent-architecture`). The working tree is clean. `git diff --stat 5a1f668 2d9bada` gives 57 files changed, 758 insertions and 11 deletions. The nested `market-sentinel/` folder from the browser upload is gone from HEAD (0 tracked paths under it).

**Bottom line:** The setup itself holds up. `verify_setup.py` passes 9 of 9 and the 16 generated agent files are current. But the Phase 0 exit gate is not met: MS-003 and MS-004 are open, `main` is unprotected, and the progress and task documents are out of date. The 5% / five-trading-day objective is not written down anywhere, and D-014 contradicts it. **Phase 1 is not ready.** I did not edit any file.

## Acceptance criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| MS-002: `python3 scripts/verify_setup.py` passes | Met | 9 of 9 checks passed, exit 0 (Python 3.13.14) |
| MS-002: independent review recorded (implied for every task, TASKS.md line 3) | Not met | Only `docs/reviews/TEMPLATE.md` exists. This review is the first, it is not cross-tool, and it is not saved yet. |
| Phase 0 gate: `verify_setup.py` passes | Met | As above |
| Phase 0 gate: both tools list all eight agents | Not verified | MS-003 is still Ready. PROGRESS.md:18 and :20 infer the agents from start-up or request data, not from `/agents` or a Codex prompt. The local Codex is 0.177.4, but PROGRESS.md:20 records 0.179.0. |
| Phase 0 gate: owner approves the setup branch | Met (inferred) | The owner merged PR #1 into `main` (2d9bada) |
| Definition of done: PROGRESS.md and TASKS.md are current | Not met | See findings M1 and M2 |
| Definition of done: no open blocker or major finding | Not met | See the findings below |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| major | docs/PROGRESS.md:4, 10, 26-35, log at 37+ | **M1. Progress file is stale.** It says the branch is "not merged", but `main` is at 2d9bada, the PR #1 merge. "Next" item 2 (merge) is already done, and the log has no merge entry. Line 28 "Blocked: Nothing" hides the open gate items. An agent that reads the current phase from this file gets a false picture of the state. | Definition of done; AGENTS "Current phase: see docs/PROGRESS.md" |
| major | docs/TASKS.md:13-17 | **M2. Task statuses are stale.** MS-002 is still "In review" although it is merged without a recorded review. MS-004 says "Review the setup branch in Codex CLI", but that branch is merged; the review now has to cover `main`. MS-006 is Backlog, but WORKFLOW.md:80 says to protect `main` "after the first push", which has already happened. | Definition of done |
| major | docs/ (none); docs/DECISIONS.md:30; docs/TASKS.md:57; docs/REQUIREMENTS.md FR-5 | **M3. Original objective missing and contradicted.** A grep of AGENTS.md, README.md, docs/ and agents/ for "5%", "five", "decline", "drop" and "crash" finds nothing. D-014 recommends "1-day and 10-day horizons", and MS-401 leaves the target open. So Phase 4 could pick a different target without anyone seeing a conflict. The record also needs to state:<br>- the reference price (close-to-close, or the minimum close or intraday low within 5 sessions);<br>- the price adjustment (DI-5);<br>- the trading calendar;<br>- that the output is framed as a calibrated probability of a risk event, not a sell signal (FS-1, FS-4, ML-6);<br>- that overlapping 5-day labels need a purge and an embargo of at least 5 sessions (ML-2).<br>Changing D-014 or adding a requirement needs the owner. | FS-1, ML-2, ML-6, DI-5 |
| major | GitHub repo settings; docs/TASKS.md:17; docs/WORKFLOW.md:80-81 | **M4. `main` has no protection.** `gh api .../branches/main/protection` returns 404 "Branch not protected", and `.../rules/branches/main` and `.../rulesets` return `[]`. The only controls agents cannot skip locally are missing on a public repo. Local command rules can be bypassed (for example `git -C . push`), so a direct or force push to `main` is not stopped server-side. | Approval gates 1-2; SEC-5 least privilege |
| major | docs/TASKS.md:15; docs/reviews/ | **M5. Merged without a recorded review.** No review was saved before the merge. WORKFLOW steps 6-10 and the Definition of done require an independent review before approval. The step was skipped once, so it needs to be recorded after the fact (this review, plus MS-004 or an owner-approved substitute). | Definition of done; D-005 |
| minor | docs/TASKS.md:19-27 (Phase 1 and later tables) | **No Status column after Phase 0.** Phase 1 to 8 tables have no Status column. MS-101 depends only on MS-005, which is Done, so by the rule on line 3 MS-101 already looks Ready even though the Phase 0 gate is open. It should also depend on MS-003, MS-004 and MS-006, or the gate should be stated explicitly. | AGENTS approval gate 5 |
| minor | docs/TASKS.md:26; agents/ms-security.md (Boundaries) | **Owner cannot do the work.** MS-104 (secret and dependency scanning in CI) is owned by `ms-security`, which may not edit files. The CI or config work has to be handed to `ms-builder`, with `ms-security` verifying. | AGENTS "hand off instead of editing" |
| minor | docs/DECISIONS.md:23; docs/PROGRESS.md:35 | **D-007 still Proposed.** D-007 is "needed by Phase 0" and still Proposed, yet the generator it describes is built and enforced by `verify_setup.py`. The owner should accept it before closing Phase 0. | Approval gate 4 |
| minor | .claude/settings.json:4-12; .codex/rules/approvals.rules | **Some gated actions have no prompt.**<br>- Gate 2 deletions (`git branch -D`, `git tag -d`) are not prompted in either tool. `codex execpolicy check ... git branch -D foo` gives `matchedRules: []`.<br>- Gate 3 (adding a dependency) is instruction-only: there is no ask rule for `pip install`, `uv add` or `npm install`. This matters from Phase 1 (MS-102).<br>- In Claude Code, `git push origin main --force` falls into "ask", not "deny", because the deny pattern needs the flag first.<br>WORKFLOW.md:76-78 documents part of this limitation. | Approval gates 2-3; SEC-5. Refer to `ms-security`. |
| minor | docs/PROGRESS.md:20; docs/WORKFLOW.md:74 | **Codex version mismatch.** The recorded Codex version (0.179.0) is not the one installed here (0.177.4). The evidence cannot be re-run as stated. | TEST-5 |
| note | docs/DECISIONS.md:16 (D-005); README.md "Work on the project" step 2; WORKFLOW.md | **Claude-only workflow needs a superseding decision.** A Claude-only development and review workflow conflicts with Accepted D-005 and with the README, so it needs a new decision approved by the owner (gate 4). Keep `.codex/` and the generator unchanged so that cross-tool review can resume later. |
| note | docs/WORKFLOW.md "What is enforced" | **Reviewer write access is not tool-enforced.** Reviewer and security agents have Bash, so "does not edit" is only an instruction. This is documented correctly. Running reviews with `--permission-mode plan`, as WORKFLOW suggests, is the stronger control. |
| note | scripts/verify_setup.py:39, 151-164 | **Secret scan has limited coverage.** The scan is regex-based and only covers the working tree, not Git history. It is fine for Phase 0; MS-104 should add a history scan. | SEC-1 |

No blockers. No FS-1 advice wording was found in the existing documents. FS and ML rules are not yet exercised because there is no code.

## Checks run

| Command | Result |
| --- | --- |
| `git log --oneline -5`; `git status --short` | HEAD 2d9bada; tree clean |
| `python3 --version` | 3.13.14 |
| `python3 scripts/verify_setup.py` | 9 of 9 passed, exit 0 |
| `python3 scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| `git diff --stat 5a1f668 2d9bada` | 57 files, +758/-11; the nested folder was removed |
| grep for 5% / five / decline / drop / crash / horizon in AGENTS.md, README.md, docs, agents | No mention of the 5% / five-day objective; D-014 says 1-day and 10-day |
| `head` of `.claude/agents/ms-*.md` | Eight agents. `tools` match the specs. Reviewer and security have no Edit or Write. |
| `claude --help` | The `--agent` and `--permission-mode` flags exist, so the WORKFLOW review command is valid |
| `codex --version` | codex-cli 0.177.4 |
| `codex execpolicy check --rules .codex/rules/approvals.rules git push origin main --force` | prompt (from the push rule) |
| `codex execpolicy check ... git branch -D foo` | no rule matched |
| `gh api repos/surya30461/market-sentinel/branches/main/protection` | 404 Branch not protected |
| `gh api .../rules/branches/main`, `gh api .../rulesets` | `[]`, `[]` |
| `gh api repos/surya30461/market-sentinel --jq .visibility,.default_branch` | public, main |

## Not checked

- Whether Claude Code `/agents` or a Codex session actually lists all eight agents interactively (MS-003). I am a subagent and did not start new sessions.
- Any agent completing a real task. A Codex cross-tool review was not run.
- Whether `.env` exists or what it contains: reading it is denied by policy and SEC-1.
- Git history before 5a1f668, and a secret scan of the whole history (only the working tree was scanned, by `verify_setup.py`).
- The licence and terms of the candidate data sources in D-010 (out of Phase 0 scope).
- The behaviour of Claude Code permission patterns beyond reading `settings.json`. I did not attempt any gated command.

## What must be done before Phase 1

1. Fix M1 and M2: update PROGRESS.md and TASKS.md for the merged state.
2. Fix M3: record the 5% / five-trading-day objective with a precise label definition, and reconcile D-014 (the owner approves the change).
3. Fix M4: the owner protects `main`.
4. Fix M5: save this review under `docs/reviews/`, and either complete MS-004 or have the owner accept a review that is not cross-tool.
5. Complete MS-003.
6. The owner accepts D-007, and D-008 and D-009 (or settles them through MS-101).
