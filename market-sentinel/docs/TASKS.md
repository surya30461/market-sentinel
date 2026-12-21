# Tasks

Status: Backlog, Ready, In progress, In review, Blocked, Done. A task is Ready when its
dependencies are Done and its decisions are Accepted. "Independent review recorded" is
an implied criterion of every task. Phases 2 to 8 are refined by `ms-planner` before
they start.

## Phase 0: Setup

| ID | Task | Owner | Status | Acceptance criteria |
| --- | --- | --- | --- | --- |
| MS-001 | Create the public GitHub repository and push `main` | Owner | Blocked | Repository is public; `origin/main` holds the initial commit |
| MS-002 | Create structure, rules, agents and documents | ms-planner | In review | `python3 scripts/verify_setup.py` passes |
| MS-003 | Confirm agent recognition in the owner's own tools | Owner | Ready | `/agents` in Claude Code and a prompt in Codex each show all eight |
| MS-004 | Review the setup branch in Codex CLI | ms-reviewer | Ready | Verdict saved in `docs/reviews/` with no open blocker or major finding |
| MS-005 | Approve the commit and push of the setup branch | Owner | Backlog | Explicit approval given |
| MS-006 | Protect `main` on GitHub | Owner | Backlog | Pull request required; force push blocked |

## Phase 1: Foundation

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-101 | Settle tooling and storage (D-008, D-009) | ms-planner | MS-005 | NFR-4 | Both decisions Accepted |
| MS-102 | Package skeleton, lockfile, lint, type and test setup | ms-builder | MS-101 | NFR-2 | Clean checkout installs and all checks pass |
| MS-103 | CI running checks and `scripts/verify_setup.py` | ms-builder | MS-102 | NFR-6 | Read-only token; actions pinned by commit; a failing test fails CI |
| MS-104 | Secret and dependency scanning | ms-security | MS-103 | NFR-5, NFR-8 | A planted fake secret is caught; licence report produced |
| MS-105 | Typed dataset and risk-result contracts | ms-builder | MS-102 | FR-10 | `unavailable` cannot carry a value; round-trip tests pass |
| MS-106 | Configuration and log redaction | ms-builder | MS-102 | NFR-5 | Missing setting gives a clear error; test key never appears in logs |
| MS-107 | Import-direction check | ms-tester | MS-102 | NFR-3 | A forbidden import fails the check |

## Phase 2: Data

| ID | Task | Owner | Needs | Req | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| MS-201 | Assess sources; settle D-010 and D-014 | ms-data | MS-105 | FR-1, NFR-8 | Terms cited with date read; decisions Accepted |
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
| MS-401 | Define target, horizon and D-011 | ms-ml | MS-305 | FR-5 | Agreed with `ms-risk`; decision Accepted |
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
