# Development and review workflow

Claude Code and Codex CLI work from the same rules, tasks and role specs. Whichever
tool writes a change, the **other** tool reviews it in a fresh session.

## Flow

```mermaid
flowchart LR
    P[Plan] --> B[Build]
    B --> T[Test]
    T --> R[Review in the other tool]
    R -->|changes requested| B
    R -->|security trigger| S[Security review]
    S -->|findings| B
    R -->|approve| O{Owner approves?}
    S -->|approve| O
    O -->|yes| C[Commit, push, pull request]
```

1. **Plan.** `ms-planner` adds a task to `docs/TASKS.md` with criteria and an owner.
2. **Branch.** Work on `<type>/<short-name>` from `main`, where type is `feat`, `fix`,
   `docs`, `test`, `chore` or `setup`. Never work on `main`.
3. **Claim.** Set the task to In progress and name the authoring tool. Only one tool
   edits the working tree at a time; use `git worktree` for parallel tasks.
4. **Build.** The owning agent makes the smallest change that meets the criteria.
5. **Test.** `ms-tester` runs the checks and records evidence.
6. **Review.** `ms-reviewer` runs in the other tool on the uncommitted diff.
7. **Security review.** `ms-security` runs if a trigger below applies.
8. **Resolve.** The author fixes findings and the reviewer re-checks. After two rounds
   without agreement, the owner decides.
9. **Approve.** The owner sees the diff summary, evidence and verdicts. Only then
   commit, and push only if push was approved too.
10. **Merge.** By pull request into `main`, by the owner.

## Security triggers

A new dependency, data source, endpoint or key; input parsing; authentication or
permissions; file or process access; language-model prompts; CI, agent or tool
configuration.

## Run a review

**Claude Code wrote it, Codex reviews** (the read-only sandbox blocks file changes):

```bash
codex exec --sandbox read-only "Act as the ms-reviewer role in agents/ms-reviewer.md. Review all uncommitted changes, including untracked files, for task MS-NNN in docs/TASKS.md. Return the verdict in the format of docs/reviews/TEMPLATE.md."
```

**Codex wrote it, Claude Code reviews** (plan mode blocks file edits):

```bash
claude --agent ms-reviewer --permission-mode plan "Review all uncommitted changes, including untracked files, for task MS-NNN in docs/TASKS.md. Return the verdict in the format of docs/reviews/TEMPLATE.md."
```

For a security review, use `ms-security` in place of `ms-reviewer`.

The reviewer returns text. The author saves it unchanged as
`docs/reviews/MS-NNN-<tool>.md`. Do not give the reviewer the author's
reasoning, only the task, the diff and the evidence.

If one tool is unavailable, a fresh session of the same tool may review, but record the
review as **not cross-tool** and let the owner decide whether that is enough.

## What is enforced, and what is only instructed

| Control | Claude Code | Codex CLI |
| --- | --- | --- |
| Ask before commit and push | `.claude/settings.json` | `.codex/rules/approvals.rules` |
| Protect `.env` | Read rule blocks file tools; shell scripts can still reach it | Instruction only |
| Reviewers cannot edit | No edit tools; the shell can still write | Only with `--sandbox read-only` on the parent session |
| Role boundaries | Instruction, plus the tool list | Instruction only |

- Trust the project in Codex first. In a test with Codex 0.179.0, an untrusted project
  loaded neither the agents nor `AGENTS.md`.
- Codex agent files cannot set their own sandbox. They inherit it from the parent session.
- Command rules match common forms and can be missed by unusual ones, such as
  `git -C . push`. They are a safety net, not a boundary.
- Do not use modes that bypass approvals on this repository.
- After the first push, the owner should protect `main` on GitHub: require a pull
  request and block force pushes. That is the control agents cannot skip locally.
