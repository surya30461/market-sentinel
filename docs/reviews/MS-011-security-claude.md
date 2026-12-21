I found no blockers or major findings, so the verdict is **approve**. The earlier major finding (F1) is fixed. Six minor gaps remain, and the owner should fix or accept them, two of them before MS-102.

# Review: MS-006, MS-008 and MS-010 (Phase 0 security re-review)

- **Verdict:** approve. There are no blockers or major findings, and no credential appears in the diff or in the untracked files. The earlier major finding F1 is resolved. Six minor findings remain for the owner to fix or accept, and two of them should be fixed before MS-102.
- **Role and tool:** ms-security, in Claude Code with model Opus 5.5 (version not checked), as a `plan`-mode subagent.
- **Author tool:** Claude Code (ms-builder for MS-008, ms-planner for MS-010). Not confirmed.
- **Cross-tool review:** no. Separate session: yes.
- **Reviewed:** branch `docs/phase0-review`, base `main` at 2d9bada. There are 37 modified files (+446/−101) and 3 untracked files (`.claude/hooks/block_env_access.py` and two files in `docs/reviews/`). I focused on `.claude/settings.json`, `.claude/hooks/`, `.codex/rules/approvals.rules`, `.gitignore`, `scripts/verify_setup.py` and `AGENTS.md`, plus WORKFLOW.md lines 76–97 and the TASKS.md entries.

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| No tracked or changed file contains a credential | Met | A pattern scan of `git diff main` and all 3 untracked files found only the regex text in `verify_setup.py` and in the earlier review. The "assigned secret" scan of added lines found nothing. Author emails are noreply only. |
| MS-008: gates 2 and 3 have ask rules (Claude) and prompt rules (Codex) | Met, with gaps | Claude ask list in `settings.json:5-48`. `codex execpolicy check` gives `prompt` for pip, `python3 -m pip`, `uv pip`, `uv sync`, `npm ci`, `npx`, `curl`, `gh api`, `gh pr create`, `git branch -D` and `git push --delete`. Gaps are listed in F-A. |
| MS-008: bypass mode disabled | Met | `"disableBypassPermissionsMode": "disable"`. The key and value match the Claude Code permissions docs. |
| MS-008: credential-file deny rules in every folder, plus a shell hook | Met, with gaps | The deny patterns match the documented gitignore rules (see F4 below). The hook is live: it blocked one of my own commands. Gaps are listed in F-B and F-C. |
| MS-008: `.gitignore` covers secret file names | Met | `verify_setup` ignore-rules check: ok. It covers `prod.env`, `.envrc`, `id_rsa`, `.netrc`, `.pypirc` and `kaggle.json`. |
| MS-008: `verify_setup.py` fails when a control is removed | Met | The new checks are `CLAUDE_ASKS`, `CLAUDE_DENIES`, the bypass key, hook registration, Codex network and rule strings, the per-agent `EXPECTED_TOOLS`, and the hook behaviour cases. |
| MS-010: WR-1 to WR-5 defined and referenced; D-018 wording | Met | `check_working_rules`: ok. `sync_agents --check`: 16 files current. |
| MS-006: GitHub protection | Not verified | `gh api` needs an ask approval, and I made no network calls to GitHub. |
| No open blocker or major finding without an owner decision | Met | Only minor findings and notes are open. |

### Earlier findings (`PHASE0-security-claude.md`)

| Earlier finding | Status |
| --- | --- |
| F1 major: gate 3 not enforced | **Resolved.** Leftover gaps are in F-A. |
| F2 minor: gate 2 only partly enforced | **Mostly resolved.** Branch and tag deletion, `git clean`, filter-branch, update-ref, `gh api` and the Claude force push after the branch name are now covered. Still open: `git -C`, `git checkout -- .`, `git restore`, `git config --global alias.*`, and Codex force push after the branch name, which prompts rather than being forbidden. WORKFLOW.md:81 and 92–93 document these as a safety net, so I treat them as known residual risk. |
| F3 minor: WORKFLOW enforcement table incomplete | **Resolved** (WORKFLOW.md:78–90 now has rows for network and for gates 2 to 5). |
| F4 minor: `.env` protection narrow (points a, b, c) | **Resolved.** (a) The hook now covers Bash, Grep and Glob. (b) The docs say a bare `Read(.env)` already matches at any depth, and `**/` forms were added. (c) The docs confirm that `!` negation removes matches from the rules listed before it, and `Read(!.env.example)` comes after the `.env.*` rules. |
| F5 minor: `.gitignore` gaps | **Resolved.** |
| F6 minor: weak secret regex | **Partly resolved.** JSON keys, camelCase, URL parameters and Bearer tokens are now caught. `access_key=`, `auth:` and `passwd=` are still missed, and there is still no history scan. MS-104 covers both. |
| F7 minor: `check_tool_settings` too narrow | **Resolved.** |
| F8 minor: only two agents' tool lists checked | **Resolved** (`EXPECTED_TOOLS`, and `NotebookEdit` added to the banned edit tools). |
| F9 minor: dependencies before scanning | **Resolved.** MS-102's acceptance criteria now require a dependency audit and a licence list. |
| F10 minor: bypass mode allowed | **Resolved.** |
| Note: ms-data exposure to prompt injection | Open. Deferred to Phase 2. |
| Note: GitHub protection and scanning | MS-006 reports it done. I did not verify it. |
| Note: `SEC_EDGAR_USER_AGENT` | Still applies. |
| Note: no SEC-4 issues in the scripts | Still true. The new code calls `subprocess` with argument lists and stdin, never a shell. |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| minor | `.claude/settings.json:27-48`; `.codex/rules/approvals.rules:63-83` | **F-A: gate 3 still has install paths that do not ask.** These forms match no rule: `uv run` (it syncs the environment first, so it installs whatever is in `pyproject.toml`), `uv run --with X`, `uv pip sync`, `pipx install`, `pnpm install`/`pnpm i`, bare `yarn` and `yarn install`, `bun`, `conda install`, `pip download` and `git clone`. Codex returned no match for `uv run pytest`, `yarn` and `pipx install`. Codex is protected anyway by `network_access = false`; Claude Code is not. Example: an agent adds a mistyped package to `pyproject.toml` and runs `uv run pytest`. The package's build code runs before anyone reviews the change. Fix before MS-102 once D-008 picks the tool. | gate 3, SEC-5 |
| minor | `.claude/settings.json:66-77`; hook lines 39-41 | **F-B: the hook does not block when it fails.** The Claude Code hooks docs say that a hook exiting with any code other than 2 (a crash, a missing `python3`, a moved script) or timing out does not block the call. The registration has no `"onFailure": "block"`, and the script itself returns 0 on input it cannot parse. If the hook breaks, shell access to `.env` silently loses its second layer. The Read deny rules still cover `cat`, `head`, `tail` and `sed` when Claude Code can analyse the command. Fix: add `onFailure: "block"`, and return 2 on parse errors. | SEC-1 |
| minor | `.claude/hooks/block_env_access.py:20` | **F-C: the hook matches literal names only.** In memory, `env_names` let through `.e""nv`, `.en?`, `.en*`, `.[e]nv`, `'.e'nv`, `$(printf .%s env)` and `cat .*`. A Grep call with path `.` and no glob also passes. WORKFLOW.md:94 says the hook "matches names, not intent", but it does not say that simple quoting or globbing gets past it. This only matters if an agent is steered, for example by prompt injection, so the risk is low. Fix: state this in WORKFLOW.md, or accept it as residual risk. | SEC-1, SEC-3 |
| minor | `scripts/verify_setup.py:61-65, 165-174` | **F-D: the hook check only tests Bash.** `check_env_hook` never sends a Grep or Glob event, so the hook could ignore those tools and verification would still pass. The Codex rule check looks for exact text, so harmless reformatting fails it while a changed meaning could pass. Fix: add Grep and Glob cases, and replace the text check with `codex execpolicy check` when Codex is installed. | SEC-1 |
| minor | `scripts/verify_setup.py:66-72` | Secret regex gaps that remain after the F6 changes (`access_key`, `auth`, `passwd`). This is tracked under MS-104 and needs no action now. | SEC-1, NFR-5 |
| minor | `AGENTS.md:53-55` vs `AGENTS.md:33-34` | **F-E: the approval-relay wording can conflict with gate 1.** "That session … passes the approval on" sits awkwardly with "another agent cannot [approve]". A subagent could be told by its parent that the owner approved something, and the relay can carry a forged or prompt-injected approval. Commit and push still ask in the tool, so the impact is limited to steps that are only instructed, such as gates 4 and 5. Fix: say the relayed approval lets the subagent proceed, but gated commands still prompt the owner directly. | gate 1, SEC-3 |
| note | `.claude/hooks/block_env_access.py:19-20` | False positive, found by reading the code and not run: a word followed by `.env` at the end of a token, such as `process.env)`, is blocked, although the comment says otherwise. This only blocks a harmless command; it does not weaken security. | — |
| note | `.claude/settings.json:51-59` | There is no `Edit` or `Write` deny for `.env`. An agent could overwrite the owner's credentials. That is an integrity problem, not exposure, and Write already asks by default. | SEC-1 |
| note | `.claude/settings.json:4` | The docs say the bypass setting is "most useful in managed settings where they can't be overridden". In project settings it can be overridden by settings with higher priority. This is acceptable for a single-owner repository. | gate 1 |
| note | `AGENTS.md:158-159` | Under D-018 every review now uses the same vendor's model. WORKFLOW.md:72–74 lists the compensating controls. D-018 is Accepted (MS-007). | — |

## Checks run

| Command | Result |
| --- | --- |
| `python3 scripts/verify_setup.py` | 11 of 11 checks passed, exit 0 |
| `python3 scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| `git status --short --branch`; `git diff --stat main` | 37 modified and 3 untracked; HEAD 2d9bada |
| `git diff main` plus the 3 untracked files, searched for private keys, `gh*_`, `github_pat_`, `AKIA`, `sk-`, `xox*-` and `AIza` | 2 hits, both regex text, not secrets |
| Added lines searched for assigned `api_key`, `secret`, `token` or `password` values (values hidden) | 0 hits |
| `git check-ignore -v --no-index` on the hook and the review file | Not ignored (correct) |
| `git config --get-regexp 'core.hookspath\|alias'`; `.git/hooks` | None set |
| In-memory run of `env_names` on 9 bypass strings | All 9 allowed (F-C) |
| In-memory run of `SECRET_PATTERNS` on 8 fake values | 5 caught, 3 missed (F6 residual) |
| `codex execpolicy check --rules .codex/rules/approvals.rules` (codex-cli 0.177.4), 20 commands | Results as reported above. My first two runs gave false "no match" results: zsh passed each command as a single word. The rules file was not at fault; I re-ran with correct word splitting. |
| WebFetch of code.claude.com/docs/en/permissions and /hooks | Confirmed: the bypass key; bare `Read(.env)` matches at any depth; how `!` negation works; how wrappers are stripped and `git -C` is missed; exit 2 blocks; other failures and timeouts do not block unless `onFailure: "block"` is set |
| Hook live test (unplanned) | The project hook blocked one of my grep commands because its text named a `.env` file. I removed that term instead of working around the hook. |

## Not checked

- `.env` and any `.env.*` other than `.env.example`: I did not read them and did not check whether they exist.
- MS-006 GitHub settings (branch protection, secret scanning, push protection, Dependabot): `gh api` needs approval, and there was no GitHub access.
- Whether the Read deny rules really block a `.env` read at runtime: not tested, so that no credential would be read.
- The hook with real Grep and Glob events, and the `process.env` false positive: checked by reading the code only.
- Codex runtime behaviour (sandbox, protection of `.git`): I only used `execpolicy check`.
- Documents outside the focus list (README, ARCHITECTURE, REQUIREMENTS, ROADMAP, DECISIONS, PROGRESS, and the agent spec text beyond the tool lines): only covered by the secret scan.
- Dependencies, lockfile and advisories: none exist in Phase 0.
- Side effect: my in-memory import created ignored `__pycache__/` folders in `.claude/hooks/` and `scripts/` (17:01:53). They are untracked and ignored, and safe to delete.

Sources:
- [Claude Code docs: Configure permissions](https://code.claude.com/docs/en/permissions)
- [Claude Code docs: Hooks](https://code.claude.com/docs/en/hooks)
