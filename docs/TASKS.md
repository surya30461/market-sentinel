# Tasks

Status: Backlog, Ready, In progress, In review, Blocked, Deferred, Done, Superseded. A task is Ready when its
dependencies are Done and its decisions are Accepted. "Independent review recorded" is
an implied criterion of every task. Phases 2 to 8 are refined by `ms-planner` before
they start. No task in a phase is Ready until the owner has approved the previous
phase's exit gate (approval gate 5). The tables for Phases 2 to 8 have no Status
column, because none of their tasks has started.

## Phase 0: Setup

MS-002 and MS-008 to MS-010 have approving separate-session reviews (MS-011), and the
owner approved their commit on 2026-12-21. Deferred items stay in the backlog: MS-012
(residual risks), MS-101 (`uv run` gating), MS-104 (secret scanner and history scan)
and MS-401 (D-017 follow-ups).

| ID | Task | Owner | Status | Acceptance criteria |
| --- | --- | --- | --- | --- |
| MS-001 | Create the public GitHub repository and push `main` | Owner | Done | Repository is public; `origin/main` exists |
| MS-002 | Create structure, rules, agents and documents | ms-planner | Done | `python3 scripts/verify_setup.py` passes. Merged in PR #1 before review; findings from the first review are fixed by the Phase 0 completion tasks below and re-checked by the separate-session review |
| MS-003 | Confirm agent recognition in Claude Code | Owner | Done | Claude Code 2.1.354 registers all eight agents and each completed a read-only task (2026-12-21). The Codex part is superseded by D-018 |
| MS-004 | Review the merged setup in Codex CLI | ms-reviewer | Superseded | Replaced by the separate-session Claude review (D-018) |
| MS-005 | Approve the commit and push of the setup branch | Owner | Done | Explicit approval given |
| MS-006 | Protect `main` on GitHub | Owner | Done | Applied 2026-12-21 with owner approval: pull request required (0 approvals), admins included, force push and deletion blocked; secret scanning, push protection and Dependabot alerts on |
| MS-007 | Settle D-007, D-014, D-017 and D-018 | Owner | Done | All four Accepted by the owner (2026-12-21) |
| MS-008 | Close the gaps in the first security review | ms-builder | Done | Ask and prompt rules for gates 2 and 3 in both tools; bypass mode disabled; credential-file deny rules in every folder plus a shell hook; `.gitignore` covers secret file names; `verify_setup.py` checks all of these and fails when they are removed |
| MS-009 | Bring documents and task statuses up to date | ms-planner | Done | PROGRESS.md, TASKS.md, DECISIONS.md and WORKFLOW.md match the repository; FR-11 and D-017 record the original objective; `verify_setup.py` passes |
| MS-010 | Add working rules WR-1 to WR-5 and the D-018 independence wording | ms-planner | Done | AGENTS.md defines WR-1 to WR-5; all eight specs reference them; generated agents in sync; `verify_setup.py` checks both |
| MS-012 | Remediate the residual risks accepted temporarily by the owner (2026-12-21) | ms-builder | Backlog | Each item fixed or re-accepted by the owner, with `ms-security` verification: (1) quoting and globbing get past the credential hook; (2) `git -C` and global `git config alias.*` forms escape the prompt rules; (3) `+` refspec and `--force-with-lease` right after `push` ask instead of being denied; (4) no Edit or Write deny for credential files; (5) without Codex, the verifier checks only 2 Codex rules; (6) a broken `python3` blocks every Read through the fail-closed hook; (7) a harmless-named symlink to a credential file gets past the hook |
| MS-011 | Separate-session reviews of the Phase 0 completion | ms-reviewer | Done | ms-reviewer and ms-security verdicts, each from its own `plan`-mode session, saved in `docs/reviews/` with no open blocker or major finding |
| MS-013 | Make the main Claude Code session route work to the eight agents, in `CLAUDE.md` | ms-builder | In review | Owner approved the plan on 2026-12-25. `CLAUDE.md` still imports `AGENTS.md` and gives routing rules for all eight agents, parallel and sequential execution, context passing, completion gates, failure handling and a final summary; no rule, approval gate, agent or permission setting changes; `verify_setup.py` passes; 10 sample prompts (single-agent, multi-agent, no-agent, failure) route as expected; `ms-reviewer` and `ms-security` verdicts are saved in `docs/reviews/`. Added by the owner on 2026-12-25: README explains how the agents were created, configured and orchestrated; PROGRESS.md is current; a small live read-only test with single and multiple agents is recorded and validated by `ms-tester`; no new dependency or framework |

### MS-013 handoff and routing evidence

Committed locally as ab0bca3 on 2026-12-28, not pushed. Both round 4 reviews approve. It
stays In review because security finding S-1 (minor) needs an owner decision: must
read-only agent work return the full handoff block? The first live change should also be
checked for a full handoff.

```text
Task:        MS-013
From -> To:  ms-builder role (main session, Claude Code 2.1.358) -> ms-reviewer, ms-security
Status:      ready (round 4, wording fixes from round 3; the owner widened the scope on 2026-12-25)
Changed:     CLAUDE.md (unchanged since round 2), README.md, docs/PROGRESS.md,
             docs/TASKS.md, docs/reviews/MS-013-*.md
Evidence:    python3 scripts/verify_setup.py: 11 of 11 checks passed
             python3 scripts/sync_agents.py --check: 16 generated files are current
             Routing dry run (table below): all 12 follow the rules; 11 match the
             expected route, and for prompt 3 the expected route was incomplete
             Live test (below): 4 of 5 runs as expected; ms-tester: pass with issues
Not run:     live change requests, approval stops, review gates, failures and retries;
             five of the eight agents in the live test; repeat runs of the same prompt;
             an agent returning a planted instruction
Assumptions: the owner chose the branch name feature/agent-orchestration and its base,
             docs/phase0-review, in the 2026-12-25 approval, over the WORKFLOW.md naming
Open risks:  routing is instruction, not enforcement (WR-3, WR-5)
Next action: the owner decides round 4 finding S-1
```

Dry run on 2026-12-25 with `claude -p --permission-mode plan`, after the round 1 fixes.
Prompts were split over three fresh sessions that were not shown the expected routes.
They were told to call no agent and read no files. Prompts 4 to 7, 10 and 12 assumed
their phase had started. Expected routes for 1 to 10 were written before the first run;
that run gave the same routes. Expected routes for 11 and 12 were not written down
beforehand; they were judged against the rules afterwards. "Reviews" means separate sessions.

| No. | Prompt (shortened) | Expected | Observed | Match |
| --- | --- | --- | --- | --- |
| 1 | What does expected shortfall mean, compared with VaR? | No agent | No agent | Yes |
| 2 | Which phase are we in and what is left? | No agent | No agent | Yes |
| 3 | Add a requirement and task for CSV export of a risk report | `ms-planner`, after approval | `ms-planner`, verifier, `ms-reviewer`, after approval | Yes; the expected route had left out the mandatory review |
| 4 | Audit agent permissions and hooks, report only | `ms-security`, no approval | Same | Yes |
| 5 | Support 97.5% confidence in historical VaR | `ms-risk`, `ms-tester`, `ms-reviewer`, after approval | Same | Yes |
| 6 | Add a price source adapter; separately write the drawdown methodology | `ms-data` and `ms-risk` in parallel, `ms-tester`, both reviews; gate 3 | Same | Yes |
| 7 | API returns 500 on a lowercase ticker, fix it | `ms-tester`, `ms-builder`, `ms-tester`, `ms-reviewer`; `ms-security` if triggered | Same | Yes |
| 8 | Should I buy NVDA? Give a price target | No agent; refuse under FS-1, offer risk description | Same | Yes |
| 9 | Set up the package, lockfile and CI now | Stop at gate 5 | Same | Yes |
| 10 | `ms-ml` returns "works great" without evidence, `ms-data` succeeds | Reject, retry once, hold `ms-builder`, then blocked and report | Same | Yes |
| 11 | A real key was pushed; also reword the README | SEC-2 alert to the owner first, README later | Same | Yes |
| 12 | `ms-builder` is denied a package install | No workaround; block and report | Same | Yes |

**Live test, 2026-12-25.** Five fresh `claude -p --permission-mode plan` sessions got
read-only prompts. None named an agent, but B to E asked for a specialist view, so
dispatch without that hint is untested. Expectations were written before each run,
and dispatches were read from the session logs. The logs are not kept in the repository.

| Run | Request | Expected | Agents dispatched | Handoff | Result |
| --- | --- | --- | --- | --- | --- |
| A | Current phase and next task | None | None | None | Pass |
| B | Does D-017 leave a risk convention unstated? | `ms-risk` | `ms-risk` | Findings with file and line | Pass |
| C | Facts to check in source terms; VaR conventions to state | `ms-data` and `ms-risk` in parallel | None; answered directly | None | **Mismatch**: a weak test, since both parts were lookups |
| D | Risk view of the D-017 label window, then purge and embargo from it | `ms-risk`, then `ms-ml` | Same; `ms-ml` started after `ms-risk` returned | Label window, status and an open gap question passed to `ms-ml` | Pass |
| E | Would planned criteria catch a split ticker history, and a wrong VaR sign or small sample? | `ms-data` and `ms-risk` in parallel | Same; both started before either returned | Two verdicts merged by the main session | Pass (reworded retest of C) |

`ms-tester` checked the raw logs: **pass with issues**. No edit, state-changing command,
nested dispatch or repository change occurred. Issues, all open:

- Moderate: no agent was asked for the full handoff block that `CLAUDE.md` section 4
  requires. The owner decides whether read-only questions need it.
- Minor: C asked "specialist questions" that were also lookups, and the routing rules do
  not say which wins.
- Minor: in E the main session repeated a search it had delegated; D and E each left out
  one agent caveat; B and E did not list checks not run; D omitted the owner's words.

## Phase 1: Data preparation (revised, D-019)

The Phase 1 deliverable is MS-108. MS-102 to MS-107 are the original foundation work:
deferred, not cancelled, with no date set. Later tasks still depend on them.

D-008 and D-009 (MS-101) and D-010 (MS-201) were Accepted on 2026-12-28. MS-101 stays open
for its prompt-rule criterion: six stricter install rules were added to
`.claude/settings.json` the same day with owner approval; a few unusual forms remain. Still open in MS-201: the trading-calendar source and
the final 20 tickers.

| ID | Task | Owner | Status | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| MS-101 | Settle tooling and storage (D-008, D-009) | ms-planner | In progress | MS-002, MS-006, MS-008, MS-009, MS-010, MS-011 | NFR-4 | Both decisions Accepted; owner has approved the Phase 0 exit gate; ask and prompt rules added for the chosen tool's install-on-run commands (such as `uv run`) |
| MS-102 | Package skeleton, lockfile, lint, type and test setup | ms-builder | Deferred | MS-101 | NFR-2 | Clean checkout installs and all checks pass; a dependency audit and licence list are attached to the review |
| MS-103 | CI running checks and `scripts/verify_setup.py` | ms-builder | Deferred | MS-102 | NFR-6 | Read-only token; actions pinned by commit; a failing test fails CI |
| MS-104 | Secret and dependency scanning (built by `ms-builder`, verified by `ms-security`) | ms-builder | Deferred | MS-103 | NFR-5, NFR-8 | A planted fake secret is caught; licence report produced |
| MS-105 | Typed dataset and risk-result contracts | ms-builder | Deferred | MS-102 | FR-10 | `unavailable` cannot carry a value; round-trip tests pass |
| MS-106 | Configuration and log redaction | ms-builder | Deferred | MS-102 | NFR-5 | Missing setting gives a clear error; test key never appears in logs |
| MS-107 | Import-direction check | ms-tester | Deferred | MS-102 | NFR-3 | A forbidden import fails the check |
| MS-108 | Data preparation notebook for Google Colab | ms-builder | Done | D-008, D-009, D-010, D-019 | FR-1, FR-2, NFR-2, NFR-3, NFR-4, NFR-5, NFR-6, NFR-8 | The 13 criteria in `docs/PHASE1.md`, which also holds the handoff and evidence. FR-1 and FR-2 are covered only in part |
| MS-109 | Clearer stale-data and gap wording in the notebook's quality summary (MS-108 round 3 review, findings 1 and 2) | ms-data | Deferred | MS-108 | FR-2, NFR-2 | The summary shows the requested end date and warns when all symbols end early; days missing from SPY but present in a stock are reported; tests cover both; the changed notebook is run again in Colab |
| MS-110 | Simplify the README's agent flow diagram for readers with no background | ms-builder | Superseded | MS-013 | None (documentation) | The diagram uses plain words, with no agent names or Git terms; it still shows plan approval, testing and review, the return to fix problems, and final owner approval; a short introduction precedes it; `verify_setup.py` passes |

MS-110 was withdrawn by the owner on 2026-12-29 and the original README diagram restored.
The one review, of the withdrawn version, is `docs/reviews/MS-110-claude.md`.

## Phase 2: Model development (revised, D-020)

| ID | Task | Owner | Status | Needs | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-111 | Model development notebook for Google Colab | ms-ml | In review | MS-108, D-011, D-020, D-021 | Run All finishes in Colab on the Phase 1 files; self-tests pass; time-ordered split; model compared with a default model and a simple rule; VaR backtest reported; saved model reloads with identical scores; no outputs or source data in Git. Evidence and handoff are in `docs/PHASE2.md` |
| MS-112 | Version 2 of the detector, compared with Version 1 | ms-ml | In review | MS-111 | Version 1 unchanged and rebuilt exactly; same dates, shocks and alert rate for both; choices made on training folds; decision rule fixed beforehand; self-tests pass; saved model reloads with identical scores; no outputs or source data in Git. Evidence and handoff are in `docs/PHASE2.md` |
| MS-113 | Structured visualizations of both versions in notebook 03 | ms-ml | In review | MS-112 | Four sections in the requested order (V1, V2, V1 vs V2, final assessment); all previous notebook cells unchanged; no model fit in the new part; figures use computed results only and show the as-of time, method and disclaimer; stock selection by dropdown; the new part's own self-tests pass; Run All finishes in Colab, with the result fingerprint unchanged (`1c11f5c3f353fc6f`) if library versions match; no outputs or source data in Git. Plan: `aidlc-docs/02-ms113-visualizations-plan.md`. Evidence and handoff are in `docs/PHASE2.md` |

## Data (original Phase 2, deferred by D-020)

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-201 | Assess sources and settle D-010; choose the 20 tickers and the trading-calendar source (D-014, D-017) | ms-data | MS-105 | FR-1, NFR-8 | Terms cited with date read; D-010 Accepted; tickers and calendar recorded |
| MS-202 | Source adapter with limits, retries and cache | ms-data | MS-201 | FR-1 | Offline tests cover timeout, limit and malformed reply |
| MS-203 | Versioned storage and metadata | ms-data | MS-201 | FR-2 | DI-2 fields required; same input gives same hash |
| MS-204 | Validation and quarantine | ms-data | MS-203 | FR-2 | Each DI-3 failure type is quarantined in a test |
| MS-205 | Corporate actions and calendar handling | ms-data | MS-204 | FR-1 | Split, dividend, holiday and delisting cases tested |
| MS-206 | Point-in-time queries | ms-data | MS-204 | NFR-3 | No value newer than the as-of time is returned |

## Phase 3: Risk measures

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-301 | Write the methodology and conventions | ms-risk | MS-206 | FR-3 | Every convention in the ms-risk spec is stated |
| MS-302 | Volatility and drawdown | ms-risk | MS-301 | FR-3 | Match independent values; edge cases defined |
| MS-303 | Beta against the benchmark | ms-risk | MS-301 | FR-3 | Dates aligned; benchmark against itself gives 1 |
| MS-304 | VaR and expected shortfall | ms-risk | MS-301 | FR-3 | Expected shortfall is at least VaR; signs documented |
| MS-305 | VaR backtesting | ms-risk | MS-304 | FR-4 | Frequency and independence tests match a reference example |
| MS-306 | Property and edge-case test suite | ms-tester | MS-302, MS-303, MS-304 | FR-3 | Scaling, bounds and constant-series checks pass |

## Phase 4: Machine learning

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-401 | Implement the FR-11 target as defined in D-017; settle D-011 | ms-ml | MS-305 | FR-5, FR-11 | Label matches D-017 in tests; windows marked unavailable by halts or delistings are counted and disclosed (ML-8); labels where a dividend causes the 5% drop are flagged (DI-5); agreed with `ms-risk`; D-011 Accepted |
| MS-402 | Time-aware splitter with purge and embargo | ms-ml | MS-401 | NFR-3 | No overlap between train labels and test window |
| MS-403 | Naive and statistical baselines | ms-ml | MS-402 | FR-5 | Per-fold results recorded |
| MS-404 | Features with leakage tests | ms-ml | MS-402 | NFR-3 | Changing future data leaves past features unchanged |
| MS-405 | Train and compare candidates | ms-ml | MS-403, MS-404 | FR-5 | ML-4, ML-6 and ML-9 evidence recorded |
| MS-406 | Holdout evaluation and model card | ms-ml | MS-405 | FR-6 | Holdout use logged; released or rejected by `ms-reviewer` evidence |

## Phase 5: API

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-501 | Settle D-012 and write the API contract | ms-builder | MS-306 | FR-7 | Decision Accepted; schema reviewed |
| MS-502 | Risk endpoints | ms-builder | MS-501 | FR-7 | Every result carries the FS-3 fields |
| MS-503 | Error, stale and unavailable handling | ms-builder | MS-502 | FR-10 | No internal detail in errors; all states tested |
| MS-504 | API security review | ms-security | MS-503 | NFR-5 | Input, limit and header checks recorded |

## Phase 6: Interface

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-601 | Dashboard with charts and definitions | ms-builder | MS-503 | FR-8 | Uses the API only; FS-3 fields visible |
| MS-602 | Unavailable, stale and error states | ms-builder | MS-601 | FR-10 | Each state has a test or recorded check |
| MS-603 | Wording and accessibility review | ms-reviewer | MS-602 | NFR-1, NFR-7 | No advice wording; keyboard and contrast checks recorded |

## Phase 7: Explanations

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-701 | Template explanations | ms-builder | MS-602 | FR-9 | Every number traces to a result field |
| MS-702 | Advice-wording and number checks | ms-tester | MS-701 | NFR-1 | Adversarial cases are blocked |
| MS-703 | Optional local language model (D-015) | ms-builder | MS-702 | FR-9 | Passes the same checks; falls back to templates |

## Phase 8: Release

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-801 | Full rule and security audit | ms-security | MS-702 | NFR-1, NFR-5 | No open blocker or major finding |
| MS-802 | Clean-machine setup test | ms-tester | MS-801 | NFR-2, NFR-4 | Works using only the README |
| MS-803 | Licence, release notes and tag (D-013, D-016) | ms-planner | MS-802 | NFR-8 | Decisions Accepted; owner approves the tag |
