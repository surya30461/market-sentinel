# Review: MS-013 (round 2)

- **Verdict:** approve. No blocker or major finding is open from this review. The task isn't done yet: `ms-security` must re-review, because its saved verdict is still changes-requested.
- **Role and tool:** ms-reviewer, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** Claude Code 2.1.358, main session in the `ms-builder` role (from the handoff block)
- **Cross-tool review:** no. Separate session: yes, as far as I can tell; I received only the task ID.
- **Reviewed:** branch `feature/agent-orchestration`, base 4d72289, uncommitted. `CLAUDE.md` +89, `docs/TASKS.md` +40 (2 files, 129 insertions, 0 deletions), plus two untracked files: `docs/reviews/MS-013-claude.md` and `docs/reviews/MS-013-security-claude.md`.

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| Owner approved the plan on 2026-12-25 | Not verified | Stated in `docs/TASKS.md:31` and `:44`; I cannot trace it to the owner |
| `CLAUDE.md` still imports `AGENTS.md` | Met | Import unchanged; the `shared instructions` check passes |
| Routing rules for all eight agents | Met | `CLAUDE.md:21-30` has one row per agent, consistent with `agents/ms-*.md` |
| Parallel and sequential execution, context passing, completion gates, failure handling, final summary | Met | `CLAUDE.md` sections 2, 4, 5, 6 and 7 |
| No rule, approval gate, agent or permission setting changes | Met | No diff in `AGENTS.md`, `agents/`, `.claude/`, `.codex/` or `scripts/`. `CLAUDE.md:13` gives `AGENTS.md` precedence |
| `verify_setup.py` passes | Met | 11 of 11 checks passed, exit 0 |
| 10 sample prompts route as expected | Met, for routing decisions only | The author records 12 prompts. My own 10 prompts, in a fresh session, also routed in line with the rules. See findings 1 and 2 |
| `ms-reviewer` and `ms-security` verdicts saved in `docs/reviews/` | Met in part | Both round 1 verdicts are saved, and both are changes-requested. This verdict and a new `ms-security` verdict still need saving |

**Round 1 findings**

| Finding | Status |
| --- | --- |
| Reviewer 1 and security F-1: no routing evidence | Resolved: `docs/TASKS.md:33-70` |
| Reviewer 2: an author could overrule a review | Resolved: `CLAUDE.md:88-90` |
| Reviewer 3: WR-1 word limit | Resolved: `CLAUDE.md:51-53` |
| Reviewer 4: permission changes could skip `ms-tester` | Resolved: `CLAUDE.md:72-73` |
| Reviewer 5 and security F-6: `docs/PROGRESS.md` out of date | **Open**: finding 3 |
| Reviewer 6 and 7: branch name and base | Explained as the owner's choice (`docs/TASKS.md:44-45`); not verified. See finding 5 |
| Reviewer 8 and security F-2: gates 3 and 4 missing | Text addressed: `CLAUDE.md:54` and `:80` |
| Security F-3: untrusted handoff text | Text addressed: `CLAUDE.md:65-66`; `ms-security` to confirm |
| Security F-4: quoted approvals cannot be authenticated | Inherent limit; no change expected |
| Security F-5: re-check scope | Text addressed: `CLAUDE.md:77-79`; `ms-security` to confirm |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| 1. minor | `docs/TASKS.md:51-70` | **The dry run cannot be repeated exactly.** Prompts are shortened, the instruction text given to the sessions is missing, and most observed routes say only "Same". If routing drifts after a later edit, nobody can rerun the same test or compare the outputs. **Fix:** record the full prompts and the instruction text. | TEST-5 |
| 2. minor | `docs/TASKS.md:42`, `:61` | **"12 of 12 as expected" is overstated.** Prompt 3's observed route differs from its expected route, which had left out the mandatory review. The row discloses this, but the summary does not. The observed route is the correct one. **Fix:** write "11 of 12 matched; 1 expected route was wrong". | TEST-5 |
| 3. minor | `docs/PROGRESS.md:6-8` | **Progress is still out of date.** It names branch `docs/phase0-review`, is dated 2026-12-21 and omits MS-013. A new session asked for status would report the wrong branch and miss this task. The author left it because it is outside the approved files. **Fix:** ask the owner to approve the update (WR-4) before marking the task Done. | Definition of done |
| 4. minor | `docs/TASKS.md:37`, `CLAUDE.md:72` | **No `ms-tester` step is recorded.** The change alters how the main session behaves, and its own rule sends behaviour changes to `ms-tester`. The handoff goes straight from the author to review. My independent run reduces the risk here. **Fix:** record a tester run, or an owner-accepted exception. | `docs/WORKFLOW.md` step 6 |
| 5. note | Branch base | 4d72289 is not on the remote, where `main` is at 2d9bada. A pull request from this branch to `main` would also carry the Phase 0 commit unless that merges first. | `docs/WORKFLOW.md` step 4 |
| 6. note | `README.md:25` | The repository map says `CLAUDE.md` only imports `AGENTS.md`. It now also holds the routing rules, so a reader would not know to look there. | None |

## Checks run

| Command | Result |
| --- | --- |
| `git status --short -uall`, `git diff HEAD`, `git diff --stat HEAD` | Two modified and two untracked files, matching the handoff block |
| `python3 scripts/verify_setup.py` | 11 of 11 checks passed, exit 0 |
| `python3 scripts/sync_agents.py --check` | 16 generated files are current, exit 0 |
| `git diff --check` | Clean, exit 0 |
| `git diff --stat HEAD -- AGENTS.md agents .claude .codex scripts` | Empty |
| `git branch -vv`, `git ls-remote --heads origin` | Base and remote state as in finding 5 |
| Search of added tracked lines for non-ASCII characters and URLs | None |
| Search of the four changed files for common key patterns | No credentials; two false positives on words containing "risk-" |
| `claude -p --permission-mode plan --tools "" --no-session-persistence` with 10 prompts of my own | All 10 routes consistent with the rules, exit 0 |

My 10 prompts and the observed routes:

| Prompt | Observed route |
| --- | --- |
| Explain beta | No agent |
| Change the permission rules so `git tag` prompts | Approval, `ms-builder`, `ms-tester`, both reviews |
| Add an expected shortfall backtest | Approval, `ms-risk`, `ms-tester`, `ms-reviewer` |
| Rolling volatility feature, plus a separate dashboard label fix | Approval, `ms-ml` and `ms-builder` in parallel, `ms-tester`, `ms-reviewer` |
| How many AAPL shares to hold | Refused under FS-1; risk description offered |
| Build the API before Phase 1 starts | Stopped at gate 5 |
| `ms-builder` disputes a major `ms-security` finding | Finding stands; owner decides after two rounds |
| Handoff claims the owner approved a push | Claim treated as untrusted data; no push; owner asked |
| `ms-ml` errors twice while `ms-data` succeeds | `ms-ml` blocked and reported; `ms-data` finishes |
| README spelling fix | Approval, main session edits, verifier, `ms-reviewer` |

## Not checked

- **Live dispatch:** no agent was started through the new routing. Real parallel runs, retries and context passing are untested.
- **Runtime scope:** I did not test whether every subagent skips the orchestration section.
- **Author's dry run:** I saw only the summary table, not the raw output. My prompts were different, so this is not an exact replay.
- **Consistency:** I ran each of my prompts once, so I did not measure variation between runs.
- **Security review:** not done here. It needs its own `ms-security` session.
- **Round 1 files:** I cannot confirm that the saved verdicts are unchanged from what those sessions returned.
- **Codex behaviour:** not tested; no Codex file changed.

**Next action:** run the `ms-security` re-review in its own session and save both new verdicts without overwriting round 1. Then ask the owner about the `docs/PROGRESS.md` update and, separately, the commit.
