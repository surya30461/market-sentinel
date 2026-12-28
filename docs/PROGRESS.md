# Progress

**Current phase:** 0, Setup. Phase 0 work is done and reviewed. The owner approved
the commit (2026-12-21). Push, pull request, merge and the exit gate each still need
separate approval. Phase 1 has **not** started.
**Branch:** `feature/agent-orchestration` (MS-013), based on `docs/phase0-review`
(4d72289, committed locally, not pushed). `main` is at 2d9bada and protected.
**Last updated:** 2026-12-25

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
  README (MS-013). In review until the owner approves the commit.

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
| Agent orchestration (MS-013) | Dry run of 12 prompts and five live read-only sessions. Results, including one mismatch, are in `TASKS.md` |

## Residual risks (accepted temporarily by the owner, 2026-12-21; tracked in MS-012) and notes for later phases

- The `.env` hook can be bypassed by quoting or globbing; Read deny rules and SEC-1
  remain the main controls (WORKFLOW.md).
- Command rules can be missed by unusual forms such as `git -C . push`; GitHub branch
  protection is the boundary.
- `uv run` and similar install-on-run commands are gated in MS-101, once D-008 is chosen.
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

Nothing in Phase 0. Phase 1 waits for the owner's exit-gate approval (approval gate 5).

## Next

1. Owner approves the MS-013 commit. Then, with separate approvals: push, create the
   pull requests (Phase 0 first), merge.
2. Owner approves the Phase 0 exit gate; Phase 1 then starts with MS-101.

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
