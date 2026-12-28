# Development and review workflow

**Claude-only mode is in force (D-018, accepted 2026-12-21).** Claude Code does all
development and review. A change is reviewed in a separate, read-only Claude Code
session that never saw the author's reasoning. Codex CLI stays configured, so the
cross-tool flow at the end of this file can be used again at any time.

Every agent follows the working rules WR-1 to WR-5 in `AGENTS.md`: a short plan,
all questions first, the owner's approval before any change, and fresh approval
if the scope changes.

## Flow

```mermaid
flowchart LR
    Q[Plan and questions] --> A{Owner approves plan?}
    A -->|yes| B[Build]
    B --> T[Test]
    T --> R[Review in a separate session]
    R -->|changes requested| B
    R -->|security trigger| S[Security review, separate session]
    S -->|findings| B
    R -->|approve| O{Owner approves commit?}
    S -->|approve| O
    O -->|yes| C[Commit, push, pull request: each approved]
```

1. **Plan.** `ms-planner` adds a task to `docs/TASKS.md` with criteria and an owner.
2. **Plan and questions (WR-1, WR-2).** The owning agent presents a plan of 20 words
   or fewer and every question it has. A subagent returns them to the parent session,
   which relays them to the owner.
3. **Approval (WR-3).** No change until the owner approves. If the scope changes,
   stop and ask again (WR-4).
4. **Branch.** Work on `<type>/<short-name>` from `main`, where type is `feat`, `fix`,
   `docs`, `test`, `chore` or `setup`. `main` is protected: changes arrive only by
   pull request.
5. **Build.** The owning agent makes the smallest change that meets the criteria.
6. **Test.** `ms-tester` runs the checks and records evidence (TEST-5).
7. **Review.** `ms-reviewer` runs in a new top-level session in `plan` mode (below).
8. **Security review.** `ms-security` runs the same way if a trigger below applies.
9. **Resolve.** The author fixes findings and the reviewer re-checks. After two rounds
   without agreement, the owner decides.
10. **Approve (WR-5).** The owner sees the diff summary, evidence and verdicts. Commit,
    push, pull request creation and merge each need their own explicit approval.

## Security triggers

A new dependency, data source, endpoint or key; input parsing; authentication or
permissions; file or process access; language-model prompts; CI, agent or tool
configuration.

## Run a review (Claude-only)

Run from the repository root, in a new session with nothing from the author session:

```bash
claude -p --agent ms-reviewer --permission-mode plan "Review all uncommitted changes, including untracked files, for task MS-NNN in docs/TASKS.md. Return the verdict in the format of docs/reviews/TEMPLATE.md."
```

For a security review, use `ms-security` in place of `ms-reviewer`.

- The author session may launch this command, but it passes only the task ID. It never
  passes its own reasoning. A subagent review inside the author session is only a
  pre-check, never the recorded review.
- `plan` mode stops the reviewer from editing files.
- Optionally, add `--model` to review with a different Claude model from the author's.
- Save the verdict unchanged as `docs/reviews/MS-NNN-claude.md`, marked
  **Cross-tool: no, separate session: yes**.
- At a phase exit gate the owner may also ask for one Codex review as a spot check
  (see below).

What this mode loses: a second vendor's model and a second permission system. Every
review shares Claude's blind spots. The compensating controls are separate sessions,
`plan` mode, the protected `main` branch, and the optional Codex spot check.

## What is enforced, and what is only instructed

| Control | Claude Code | Codex CLI |
| --- | --- | --- |
| Ask before commit, push, merge, PR creation | `.claude/settings.json` ask rules | `.codex/rules/approvals.rules` |
| Force push | Denied (flag before or after the branch) | Forbidden only with the flag right after `push`; other forms prompt |
| Deleting branches or tags, `git clean`, history rewrites, `gh api` | Ask rules | Prompt rules |
| Adding dependencies, `npx`/`uvx`, `curl`, `wget` (gate 3) | Ask rules | Prompt rules; network off in the sandbox |
| Bypass-permissions mode | Disabled (`disableBypassPermissionsMode`) | Not applicable; do not use approval-bypass flags |
| Protect `.env` | Read deny rules in every folder, plus a fail-closed PreToolUse hook that blocks Bash, Read, Grep and Glob calls naming a `.env` file in any letter case | Instruction only |
| Reviewers cannot edit | No edit tools, and `plan` mode | Only with `--sandbox read-only` |
| Role boundaries | Instruction, plus the tool list checked by `verify_setup.py` | Instruction only |
| Network access | Not limited for Bash; WebFetch on ms-data, ms-planner, ms-security | `network_access = false` |
| Rule changes, next phase (gates 4 and 5) | Instruction only (WR-3, WR-5) | Instruction only |
| `main` branch | GitHub protection: pull request required, admins included, no force push, no deletion | Same |

- Command rules match common forms and can be missed by unusual ones, such as
  `git -C . push`. They are a safety net. GitHub branch protection is the boundary.
- The `.env` hook matches names, not intent. It also blocks harmless commands that
  mention a `.env` name, such as `git check-ignore .env`; use the file-edit tools or
  ask the owner in that case. `.env.example` is always allowed. It is case-insensitive
  and blocks the call if it fails, but quoting or globbing (`.e""nv`, `.en?`, `cat .*`)
  gets past it. It is a second layer for honest mistakes, not a defence against a
  steered agent; the Read deny rules and SEC-1 remain the main controls. Residual
  risk reported by the MS-011 security review; **accepted temporarily by the owner on
  2026-12-21**, and tracked for remediation in MS-012.
- A `+` refspec (`git push origin +branch`) and `--force-with-lease` right after
  `push` are force pushes that ask or prompt rather than being denied. GitHub blocks
  force pushes to `main`; on other branches, the owner's answer to the prompt decides.
- Package-manager run commands that install on the fly, such as `uv run`, are not
  gated yet. MS-101 adds the rule for the tool chosen in D-008, before MS-102.
- GitHub secret scanning, push protection and Dependabot alerts are on (2026-12-21).

## Cross-tool mode (retained for future use)

Use this only if the owner switches back from D-018. Whichever tool writes a change,
the **other** tool reviews it in a fresh session.

**Claude Code wrote it, Codex reviews** (the read-only sandbox blocks file changes):

```bash
codex exec --sandbox read-only "Act as the ms-reviewer role in agents/ms-reviewer.md. Review all uncommitted changes, including untracked files, for task MS-NNN in docs/TASKS.md. Return the verdict in the format of docs/reviews/TEMPLATE.md."
```

**Codex wrote it, Claude Code reviews:** use the Claude-only review command above.

Save the result as `docs/reviews/MS-NNN-<tool>.md`.

- Trust the project in Codex first. In a test with Codex 0.179.0, an untrusted project
  loaded neither the agents nor `AGENTS.md`. The owner's machine had Codex 0.177.4 on
  2026-12-21; re-check this before using Codex again.
- Codex agent files cannot set their own sandbox. They inherit it from the parent session.
- Keep the Codex files current: edit `agents/`, then run `python3 scripts/sync_agents.py`.
