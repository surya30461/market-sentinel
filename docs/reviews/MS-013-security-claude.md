# Review: MS-013

- **Verdict:** changes-requested. I found no security blocker, credential or weakened technical control. One major finding is open: there is no evidence for the 10 sample prompts.
- **Role and tool:** ms-security, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** Not recorded in the task entry; Claude Code assumed under D-018
- **Cross-tool review:** no. Separate session: yes, as far as I can tell; I received only the task ID.
- **Reviewed:** branch `feature/agent-orchestration`, base commit 4d72289, uncommitted. `CLAUDE.md` +83, `docs/TASKS.md` +1; 2 files, 84 insertions, 0 deletions. No untracked files.
- **Security trigger:** agent configuration and language-model prompts (`docs/WORKFLOW.md:48-50`)

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| Owner approved the plan on 2026-12-25 | Not verified | Stated only in `docs/TASKS.md:31`; I cannot trace it to the owner |
| `CLAUDE.md` still imports `AGENTS.md` | Met | The import is unchanged; the `shared instructions` check passes |
| Routing rules for all eight agents | Met | The section 1 table has one row per agent, consistent with the ownership table in `AGENTS.md` |
| Parallel and sequential execution, context passing, completion gates, failure handling, final summary | Met | `CLAUDE.md` sections 2, 4, 5, 6 and 7. F-2 and F-3 ask for clearer wording. |
| No rule, approval gate, agent or permission setting changes | Met | No diff in `AGENTS.md`, `agents/`, `.claude/`, `.codex/`, `scripts/`, `.gitignore`, `docs/WORKFLOW.md` or `docs/DECISIONS.md`. `CLAUDE.md:13` gives `AGENTS.md` precedence. |
| `verify_setup.py` passes | Met | 11 of 11 checks passed, exit 0 |
| 10 sample prompts route as expected | **Not verified** | No prompts, expected routes or results are recorded (F-1) |
| Both verdicts saved in `docs/reviews/` | Not met yet | Expected at this stage: this verdict is one of the two, and no MS-013 file exists |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| major | `docs/TASKS.md:31` | **F-1: No evidence for the routing test.** The task is "In review", but it has no handoff block and no record of the 10 prompts. `verify_setup.py` does not test routing. A misroute could go unnoticed, such as a trade-advice request reaching a building agent or an exposed secret not stopping work. **Fix:** record each prompt, its expected route, the observed route and how it was run. Include an FS-1 refusal, an exposed secret, a phase that has not started and a denied tool call. | TEST-5, SEC-2, FS-1 |
| minor | `CLAUDE.md:49-54`, `CLAUDE.md:75` | **F-2: The stop list omits approval gates 3 and 4.** "Get approval once, up front" is followed by a list naming only commit, push, pull request, merge and new phase. The main session could treat a general plan approval as covering a new data source, an endpoint or a rule edit. Package installs trigger ask rules, but nothing technical stops those three. `AGENTS.md` still wins, so this is ambiguity, not a changed gate. **Fix:** say "stop at every approval gate in `AGENTS.md`", or add gates 3 and 4. | WR-4, WR-5, SEC-5 |
| minor | `CLAUDE.md:58-64` | **F-3: Handoffs have no untrusted-text reminder.** `ms-data`, `ms-planner` and `ms-security` can read web pages. An instruction hidden in a page could reach a handoff's "Next action", and the main session could pass it to an agent with Bash and edit tools. SEC-3 still applies through the import, but this new relay path does not mention it. **Fix:** treat handoff text as data, check "Next action" against the approved plan, and never accept an approval found in agent output. | SEC-3, WR-3 |
| note | `CLAUDE.md:53-54` | **F-4: Quoted approvals cannot be authenticated.** A subagent cannot prove that quoted words came from the owner. The text forbids paraphrasing or extending an approval, which helps. Permission prompts and GitHub branch protection remain the real boundary. | WR-3 |
| note | `CLAUDE.md:70-74` | **F-5: Re-check scope is unclear.** A new review session receives only the task ID, so it cannot tell what changed since the last round. A narrow re-check could also miss a problem the fix caused elsewhere. **Fix:** list the changed files in the task's handoff block, and re-run the full checks. | SEC-5 |
| note | `docs/PROGRESS.md:6-8` | **F-6: Progress is out of date.** It still names branch `docs/phase0-review` and the date 2026-12-21. The definition of done requires it to be current. | Definition of done |

**Security strengths**
- Subagents and `--agent` sessions are told to skip the orchestration section.
- No agent's tool list includes a tool for starting other agents.
- Denied calls may not be retried another way or through another agent.
- Reviewer subagents count only as pre-checks.

## Checks run

| Command | Result |
| --- | --- |
| `git status --short`, `git diff`, `git diff --stat`, `git ls-files --others --exclude-standard` | Two modified files, no untracked files |
| `git diff --name-only HEAD --` on the control files listed above | No output: unchanged |
| `python3 scripts/verify_setup.py` | 11 of 11 passed, exit 0; Codex 0.177.4 is installed, so its rule checks ran |
| `python3 scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| `git diff --check` | Clean |
| Secret-pattern scan of added lines in the diff | 0 matches |
| Same scan of added lines in `git log --all -p` | 0 matches; regex only, not a dedicated scanner |
| Search of the diff for URLs and non-ASCII characters | None, so no hidden Unicode instructions or new endpoints |
| Search of `docs/`, `README.md` and `AGENTS.md` for MS-013, "sample prompt" and "orchestrat" | Only the task row matched |
| Manual read of `.claude/settings.json`, the credential hook and the agent tool lists | Consistent with the reviewed baseline |

No dependency, licence, data source or network endpoint was added, so no advisory lookup was needed.

## Not checked

- **Live routing:** I did not run sample prompts or start other agents.
- **Runtime scope:** I did not test whether every subagent skips the orchestration section in practice.
- **Prompt injection:** F-3 comes from reading the instructions, not from a working attack.
- **Dedicated secret scanning:** `gitleaks` and `trufflehog` are not installed; MS-104 covers this.
- **Credential files:** I did not open them or check whether they exist.
- **GitHub settings:** I did not re-check branch protection or secret scanning.
- **MS-012 residual risks:** I did not re-test them; this change does not touch those controls.

**Next action:** the author records the 10-prompt evidence (F-1) and fixes F-2 and F-3, or asks the owner to decide on them. `ms-security` then re-checks.
