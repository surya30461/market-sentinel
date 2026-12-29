# Review: MS-110

- **Verdict:** changes-requested
- **Role and tool:** ms-reviewer, in Claude Code 2.1.358, `plan` mode
- **Author tool:** Claude Code (main session, `ms-builder` role)
- **Cross-tool review:** no. Separate session: yes.
- **Reviewed:** branch `feat/phase1-data-preparation`, base commit `1f48d5a`, uncommitted changes. `git diff --stat`: `README.md` 25 lines, `docs/TASKS.md` 18 lines; 33 insertions, 10 deletions. There are no untracked files.

The wording and flow are good. One major finding is open: the numbered labels may not display on GitHub, and nobody has checked. A small label change or a rendering check would close it.

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| Plain words, with no agent names or Git terms | Met in the source; display not verified | `README.md:75-86` has no `ms-*` names and no "commit", "push", "branch" or "merge". See finding 1 |
| Still shows plan approval | Met | Nodes D and E, lines 78-81 |
| Still shows testing and review | Met | Node G, line 82 |
| Still shows the return to fix problems | Met | `G -->|Problem found| F` and `H -->|"No, fix it"| F`, lines 83 and 85 |
| Still shows final owner approval | Met | Nodes H and I, lines 84-86 |
| A short introduction precedes it | Met | `README.md:70-72` |
| `verify_setup.py` passes | Met | Re-run: 11 of 11 checks passed, exit 0 |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| major | `README.md:76-86` | **Eight of the nine boxes may show an error instead of their text.** Their labels start with a number, a full stop and a space (`"1. You ask for something"`), which Markdown reads as a list. From my own knowledge, some Mermaid 11 releases replace such labels with "Unsupported markdown: list". The old diagram had no numbered labels, so it is no evidence that these work. I don't know which version GitHub runs. The only local copy, Mermaid 12.2.0 in VS Code, falls back to the original text, so a good local preview would not settle it. The handoff lists GitHub rendering as not run, although the diagram is the whole deliverable. **Fix:** remove the list pattern, for example `"Step 1: You ask for something"`, or record evidence that this exact diagram displays correctly on GitHub. | TEST-5; definition of done (criteria mapped to evidence) |
| minor | `docs/PROGRESS.md:8, 30-35, 79-84` | **The progress file does not mention MS-110.** It was last updated on 2026-12-28 and has no entry for this task under "In progress", "Next" or the log. Someone resuming from it would not know the change exists. | Definition of done |
| note | `README.md:86` | "8. The work is saved" combines commit, push, pull request and merge, which each need separate approval (`docs/WORKFLOW.md:43-44`). This is reasonable for beginners, but the handoff's list of simplifications omits it. | WR-5 |
| note | `README.md:71-72` | "Nothing is saved … until you say yes" sounds like a guarantee, but the command rules can be missed by unusual forms. Lines 65-67 and 89-90 state the limits, so no change is needed. | None |

## Checks run

| Command | Result |
| --- | --- |
| `git status --short`, `git diff`, `git ls-files -o --exclude-standard` | Two modified files, matching the handoff; no untracked files |
| `python3 scripts/verify_setup.py` | 11 of 11 checks passed, exit 0 |
| `git diff --check` | No output |
| `python3 scripts/sync_agents.py --check` | 16 generated files are current |
| Read the diagram's nodes and arrows against `docs/WORKFLOW.md` and `CLAUDE.md` | The flow is consistent, apart from the simplifications noted |
| Read the label code in VS Code's bundled Mermaid 12.2.0 (`chunk-RRTVHS3F.js`, `markdownToHTML`) | Unsupported Markdown types, including lists, log a warning and return the original text |
| `git status --short` after the review | Same two files; the review changed nothing |

## Not checked

- How the diagram displays on GitHub, or in any renderer. I read the label code but did not draw the diagram.
- Which Mermaid version GitHub uses, and which Mermaid 11 releases are affected.
- The handoff's statement that the owner approved the plan and exact diagram on 2026-12-29. Nothing in the repository shows it. If the labels change, the author should confirm the new wording with the owner (WR-4).
- `pytest`: not run, because no code changed.
- Security review: I saw no trigger in this documentation-only change.
