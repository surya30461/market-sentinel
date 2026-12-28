# Review: MS-013

- **Verdict:** changes-requested
- **Role and tool:** ms-reviewer, in Claude Code (2.1.358)
- **Author tool:** Claude Code, presumed from D-018; no handoff block states it
- **Cross-tool review:** no. Separate session: yes (`plan` mode)
- **Reviewed:** branch `feature/agent-orchestration`, base 4d72289, uncommitted changes. `CLAUDE.md` +83, `docs/TASKS.md` +1; 2 files, 84 insertions, no untracked files

The routing text broadly matches `AGENTS.md`, the role specs and D-018. One major finding blocks approval: there is no evidence for the 10-prompt criterion.

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| Owner approved the plan on 2026-12-25 | Not verified | Stated only in `docs/TASKS.md:31`; this session cannot confirm it |
| `CLAUDE.md` still imports `AGENTS.md` | Met | The import is unchanged, and the verifier's "shared instructions" check passes |
| Routing rules for all eight agents | Met | The table in section 1 has all eight, and its boundaries agree with `agents/ms-*.md` |
| Parallel and sequential execution, context passing, completion gates, failure handling, final summary | Met | Sections 2, 4, 5, 6 and 7. See the minor findings on wording |
| No rule, approval gate, agent or permission setting changes | Met | No diff in `AGENTS.md`, `agents/`, `.claude/`, `.codex/` or `scripts/` |
| `verify_setup.py` passes | Met | 11 of 11 checks passed, exit 0 |
| 10 sample prompts route as expected | **Not met** | No prompts, expected routes or results are recorded (finding 1) |
| `ms-reviewer` and `ms-security` verdicts saved in `docs/reviews/` | Not met yet | No MS-013 file exists. This verdict still has to be saved, and `ms-security` is required because agent configuration is a security trigger |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| 1. major | `docs/TASKS.md:31` | The 10-prompt criterion has no evidence. Searching `docs/` and `README.md` finds only the criterion itself, and there is no handoff block. The verifier checks only that `CLAUDE.md` contains the import, so wrong routing would pass every recorded check. **Fix:** record each prompt, its expected route, its actual route and the command used. | TEST-5, handoff format |
| 2. minor | `CLAUDE.md`, section 6, "Agents disagree" | "The agent that owns the file or topic decides" has no exception for review findings. If `ms-security` raises a major finding on a file `ms-builder` owns, this line can be read as letting the author overrule it. Section 5, item 3 sends the same dispute to the owner after two rounds. **Fix:** exclude review findings and point to section 5. | D-018, definition of done |
| 3. minor | `CLAUDE.md`, section 3, first bullet | The combined plan must name agents, files and review sessions, but the bullet does not repeat WR-1's limit of 20 words in total. A multi-agent plan will probably exceed the limit or leave items out. **Fix:** say the plan itself stays within 20 words, and list agents, files and questions separately, if the owner accepts that reading. | WR-1 |
| 4. minor | `CLAUDE.md`, section 5, item 1 | For "documents or configuration" the main session runs only the verifier. A change to `.claude/settings.json` is both configuration and a behaviour change, so the two sentences give different answers. A permission change could skip `ms-tester`. **Fix:** limit the exception to changes with no behaviour effect. | TEST-1, `docs/WORKFLOW.md` step 6 |
| 5. minor | `docs/PROGRESS.md:6-8` | The file is out of date. It names the branch `docs/phase0-review`, was last updated 2026-12-21 and does not mention MS-013. A new session asked for status would report the wrong branch and miss this task. | Definition of done |
| 6. minor | Branch name | `feature/agent-orchestration` does not use an allowed type; the workflow lists `feat`, not `feature`. | `docs/WORKFLOW.md` step 4 |
| 7. note | Branch base | The branch starts from 4d72289, which is not in `main` or on any remote-tracking branch here. Unless Phase 0 merges first, a pull request to `main` would also carry that commit. | `docs/WORKFLOW.md` step 4 |
| 8. note | `CLAUDE.md`, section 5, item 4 | The stop list leaves out gate 3 (dependencies, sources, endpoints) and gate 4 (rule changes). `AGENTS.md` still applies, so nothing is loosened. A pointer to "all approval gates" would avoid a partial copy. | Approval gates |

## Checks run

| Command | Result |
| --- | --- |
| `git status --short -uall`, `git diff`, `git diff --stat` | Two modified files, no untracked files |
| `python3 scripts/verify_setup.py` | 11 of 11 checks passed, exit 0 |
| `python3 scripts/sync_agents.py --check` | 16 generated files are current, exit 0 |
| `git diff --check` | No whitespace errors, exit 0 |
| `git diff --stat HEAD -- AGENTS.md agents .claude .codex scripts` | Empty |
| `git branch -avv`, `git log origin/main` | Base and branch state as in findings 6 and 7 |
| `grep -rniE "sample prompt\|MS-013\|orchestrat" docs README.md` | Only `docs/TASKS.md:31` matches |
| `claude -p` routing dry run with 10 prompts of my own | **Did not run.** The credential hook blocked the call because one prompt mentioned a credential file name. I did not retry it |

## Not checked

- **Live routing:** I compared the routing rules with the specs by reading only. No agent was dispatched.
- **Parallel dispatch, retries and the subagent skip clause:** not exercised.
- **Security review:** not done here; it needs its own `ms-security` session.
- **Remote state:** branch findings use local remote-tracking references; I did not fetch.
- **Codex behaviour:** not tested. This change does not touch Codex files.

**Next action:** the author records the 10-prompt evidence and addresses findings 2 to 6. Then re-run this review and run the `ms-security` review.
