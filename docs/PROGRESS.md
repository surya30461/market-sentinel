# Progress

**Current phase:** 2, Model development (revised scope, D-020). The owner approved the
Phase 1 exit and this scope on 2026-12-29. MS-111 and MS-112 are in review; see
`docs/PHASE2.md`. MS-113 is in review too.
**Branch:** `feat/phase2-visualizations`, from `main` at ede9070, which holds the merged
MS-111 and MS-112 work (pull request #4). The owner approved the MS-113
commit, push and merge on 2026-12-31.
**Last updated:** 2026-12-31

## Done

- Public repository and setup merged into `main` by pull request #1 (MS-001, MS-005).
- Working rules WR-1 to WR-5 added to AGENTS.md and referenced by all eight agent
  specs; D-018 independence wording in AGENTS.md (MS-010).
- D-007, D-014, D-017 and D-018 accepted by the owner (MS-007). D-005 is superseded.
- Original objective recorded: probability of a 5% or greater decline within five
  trading days (FR-11, D-017).
- Claude-only workflow with separate-session, `plan`-mode review in force; Codex
  configuration retained, generated and checked (D-018).
- Security gaps closed (MS-008): ask and prompt rules for gates 2 and 3 in both
  tools, bypass mode disabled, credential-file deny rules in every folder, a
  fail-closed shell hook, more secret file names ignored, and a verifier that checks
  the full reviewed baseline.
- `main` protected on GitHub, with secret scanning, push protection and Dependabot
  alerts on (MS-006).
- Agent orchestration rules added to `CLAUDE.md`, and the agent setup described in the
  README (MS-013). Committed locally; in review until the owner decides finding S-1.
- D-008, D-009, D-010 and D-019 accepted by the owner (2026-12-28).

## In progress

- MS-113: charts of both versions added to notebook 03. The Colab run on 2026-12-31 finished with the
  same result fingerprint, and the owner checked it. The separate-session review is open.
- MS-112: Version 2 ran end to end in Colab on 2026-12-29 and passed all seven checks of the rule
  fixed beforehand (D-022). The separate-session reviews and a test on new data are open.
- MS-111: the notebook ran end to end in Colab on 2026-12-29. The separate-session reviews are
  open. The model did not meaningfully beat a simple rule, so it stays an experiment (ML-4).
- MS-108: done. The final notebook passed its real Colab run and both round 3 reviews
  approved it (2026-12-28). Two minor summary-wording findings are deferred to MS-109.
- Six install ask rules for `.venv` and other interpreter paths were added to
  `.claude/settings.json` and to the verifier's baseline (owner approved 2026-12-28).

## Verification

| Check | Result |
| --- | --- |
| `python3 scripts/verify_setup.py` | 11 of 11 checks pass |
| Verifier fails when controls are removed | Confirmed on scratch copies: removed ask and deny rules, a Codex rule, the hook's fail-closed setting, case handling, a WR reference, an agent tool, an ignore entry, and planted fake secrets each fail |
| `python3 scripts/sync_agents.py --check` | 16 generated files are current |
| Claude Code 2.1.354 recognises the agents | All eight registered; each completed a read-only task |
| Codex rules (codex-cli 0.177.4, `execpolicy check`) | Installs, downloads, deletions, `gh api` and push prompt; force push forbidden; `git status` unmatched |
| `.env` hook | Blocks Bash, Read, Grep and Glob calls naming a credential file, in any case; allows `.env.example`; blocks on unreadable or wrong-shape input; registered with `onFailure: block` |
| GitHub `main` protection (API read-back) | Pull request required (0 approvals), admins included, force push and deletion blocked |
| GitHub security features (API read-back) | Secret scanning on, push protection on, Dependabot alerts on |
| Credentials in git history and the diff | None found |
| Separate-session reviews (MS-011), each a `claude -p --agent … --permission-mode plan` process launched from the shell | ms-reviewer: changes requested, then **approve** (`MS-011-claude.md`, `MS-011-claude-r2.md`). ms-security: **approve**, then **approve** (`MS-011-security-claude.md`, `MS-011-security-claude-r2.md`). Final ms-security check of the last hook fixes: `MS-011-security-claude-r3.md` |
| Agent orchestration (MS-013) | Dry run of 12 prompts and five live read-only sessions. Results, including one mismatch, are in `TASKS.md`. Round 4 reviews: both **approve** (`MS-013-claude-r4.md`, `MS-013-security-claude-r4.md`) |
| Data preparation (MS-108) | Evidence is in `PHASE1.md`. Round 1 reviews: both **changes-requested** (`MS-108-claude.md`, `MS-108-security-claude.md`). Round 2: ms-reviewer **changes-requested** (`MS-108-claude-r2.md`); ms-security **approve**, with conditions (`MS-108-security-claude-r2.md`). Round 3: both **approve** (`MS-108-claude-r3.md`, `MS-108-security-claude-r3.md`) |

## Residual risks (accepted temporarily by the owner, 2026-12-21; tracked in MS-012) and notes for later phases

- The `.env` hook can be bypassed by quoting or globbing; Read deny rules and SEC-1
  remain the main controls (WORKFLOW.md).
- Command rules can be missed by unusual forms such as `git -C . push`; GitHub branch
  protection is the boundary.
- Some install forms still match no ask rule, such as `python3.13 -m pip install`
  (MS-108 security review, round 2). Follow up under MS-101.
- Secret regex still misses some forms (`access_key`, `passwd`); MS-104 adds a real
  scanner and a history scan.
- Every review now uses the same vendor's model (D-018); a Codex spot check at phase
  gates remains possible.
- For MS-401 (review notes on D-017): count and disclose windows marked unavailable by
  halts or delistings, since they may hide the worst declines (ML-8); flag labels
  where a large dividend causes the 5% drop (DI-5).

- Note, not an accepted risk: agent routing is instruction only and can vary between
  runs (MS-013).
- The MS-013 live test suggests two additions for `ms-planner`: a ticker-change test in
  MS-205, and signed-value and minimum-sample tests for VaR in MS-304.

## Blocked

Nothing.

## Next

1. MS-109: fix the two summary-wording findings.
2. Owner decides MS-013 finding S-1 (handoff block for read-only work).
3. MS-111, MS-112 and MS-113: run the separate-session reviews, then fix the findings.
4. Final test of Version 2 on new data, when at least 60 trading days are available.

## Log

| Date | Entry |
| --- | --- |
| 2026-12-21 | Phase 0 files created and checked locally |
| 2026-12-21 | Owner created the GitHub repository and pushed `main` |
| 2026-12-21 | Browser upload replaced `main` with 21 files in a nested folder, without dotfiles |
| 2026-12-21 | Setup branch restarted from `main`; layout fixed and missing files added |
| 2026-12-21 | PR #1 merged into `main` (2d9bada) |
| 2026-12-21 | Phase 0 review: agents exercised, first reviews saved, original objective recorded |
| 2026-12-21 | Owner accepted D-007, D-014, D-017, D-018 and the WR rules |
| 2026-12-21 | `main` protected; secret scanning, push protection and Dependabot alerts on |
| 2026-12-21 | Security gaps closed; separate-session reviews run and findings fixed |
| 2026-12-21 | Owner accepted the residual risks temporarily (tracked in MS-012) and approved the Phase 0 commit |
| 2026-12-25 | MS-013: orchestration rules, routing tests and separate-session reviews |
| 2026-12-28 | Owner approved the Phase 0 exit, the revised Phase 1 scope, and D-008, D-009, D-010 and D-019 |
| 2026-12-28 | MS-108: notebook built, first real Colab run and round 1 reviews |
| 2026-12-28 | Owner accepted the risk of the exposed EODHD key (not revoked) and the uncertainty in EODHD's terms |
| 2026-12-28 | MS-013 committed locally (ab0bca3) with owner approval |
| 2026-12-28 | MS-108: round 1 fixes made, six install ask rules added, round 2 reviews done |
| 2026-12-28 | MS-108: final notebook passed its real Colab run; round 3 reviews approved; owner approved the commit |
| 2026-12-29 | Owner approved the Phase 1 exit, the revised Phase 2 scope, and D-011, D-020 and D-021 |
| 2026-12-29 | MS-111: notebook built; first complete Colab run recorded in `PHASE2.md` |
| 2026-12-29 | MS-112: owner approved the Version 2 plan; first complete Colab run recorded in `PHASE2.md` |
| 2026-12-30 | Owner approved the MS-112 commit and the push of the Phase 2 branch |
| 2026-12-31 | Phase 2 pull request #4 found merged into `main` (ede9070); MS-113: owner approved the visualization plan and a new branch |
| 2026-12-31 | MS-113: Colab run recorded in `PHASE2.md`; owner checked it and approved the commit, push and merge |
