# Review: Phase 0 security guardrails (no task ID; owner-requested Phase 0 review)

- **Verdict:** changes-requested. There are no blockers and no credential has been exposed. One major finding (F1) should be fixed before Phase 1 adds dependencies.
- **Role and tool:** ms-security, in Claude Code 2.1.354, running as a subagent.
- **Author tool:** Claude Code or Codex for the setup commit 59f314c. Not confirmed.
- **Cross-tool review:** no.
- **Reviewed:** branch `main` at 2d9bada. The working tree is clean and there is no diff, so I reviewed the whole Phase 0 tree and all 3 commits in its history (5a1f668, 59f314c, 2d9bada).

## Acceptance criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| No tracked file or commit contains a credential | Met | A full-history `git log --all -p` scan with 7 token patterns plus an "assigned secret" pattern found nothing except the regex text inside `scripts/verify_setup.py`. No `.env` file was ever committed. `verify_setup` secrets check: ok. All 3 commits use noreply author emails. |
| `.env.example` holds names only | Met | 3 variable names, all empty |
| New dependencies and endpoints have a licence or terms, a pin and a reason | Does not apply yet | Phase 0 has no dependencies. The `.env.example` names are marked as candidates under D-010, which is not Accepted. |
| Claimed controls match what is enforced | Partly met | See F2, F3 and F6 |
| No open blocker or major finding without an owner decision | Not met | F1 is open |
| verdict lists the scans run | Met | See "Checks run" |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| major | `.claude/settings.json:3-11`, `.codex/rules/approvals.rules` | Approval gate 3 (adding a dependency, data source or endpoint) is not enforced by either tool. Only the instructions cover it. Phase 1 (MS-102) is where packages first get installed. An agent could run `pip install`, `uv add` or `npm install` with a mistyped or malicious package name, and that package's install script would run on the owner's laptop with no prompt. In Claude Code, `curl` and `wget` through Bash are not limited either. Fix before MS-102: add ask (Claude) and prompt (Codex) rules for `pip install`, `python -m pip install`, `uv add`, `uv pip install`, `uv sync`, `poetry add`, `npm install`/`npm i`/`npx`, `curl` and `wget`. | SEC-5, COST-1, gate 3 |
| minor | `.claude/settings.json`, `.codex/rules/approvals.rules` | Approval gate 2 is only partly enforced. Deleting a branch or tag (`git branch -D`, `git tag -d`), `git push --delete` in Codex, `git clean -fdx`, `git checkout -- .`/`git restore`, `git filter-branch`/`git update-ref`, and `gh api` have no ask rule. `gh api` can merge a pull request or change repository settings, which gets around the `gh pr merge` and `gh repo` rules. `git config alias.*` can rename gated commands. In Codex, `git push --force` is only forbidden when the flag comes directly after `push`, so `git push origin main --force` and `+main` refspecs only get the general prompt. Those forms still get a prompt, so this is a safety net, as WORKFLOW.md:77-78 already says. | gate 2 |
| minor | `docs/WORKFLOW.md:65-72` | The "What is enforced" table leaves out network access, which differs sharply between the tools. Codex runs with `network_access = false` (`.codex/config.toml:8`). Claude Code has no network limit: ms-data, ms-planner and ms-security have WebFetch, and every agent with Bash can reach the network. The table also does not show that only gate 1 (commit and push) and part of gate 2 have rules. Gates 3 to 5 are instruction only. Add rows for network and for gates 2 to 5. | SEC-5 |
| minor | `.claude/settings.json:13-15` | The `.env` protection is narrower than it looks. (a) It only covers the file tools. Bash `cat`/`grep` can still read `.env`; WORKFLOW.md:70 says so. (b) A pattern written without a leading `/` or `**/` (`Read(.env)`) may only match relative to the current directory, so a later `ui/.env` might not be covered. I could not confirm this offline; `Read(**/.env)` and `Read(**/.env.*)` would be safer. (c) `Read(!.env.example)` is written as a gitignore-style negation. I could not confirm that deny rules support negation. The Read tool did open `.env.example` in this session. Either fix: add a PreToolUse hook that refuses Bash commands mentioning `.env`, or record this as accepted residual risk. | SEC-1 |
| minor | `.gitignore:1-7` | `git check-ignore` shows these secret-bearing names are not ignored: `prod.env` (`*.env`), `.envrc`, `id_rsa`, `.pypirc`, `.netrc`, `kaggle.json` and `*.p12`. The verify script would still catch `.envrc` (its `.env` name-prefix check), but not the others. Add them before Phase 1 tooling brings in credential files. | SEC-1 |
| minor | `scripts/verify_setup.py:39` | The "assigned secret" regex misses common forms. I tested fake values in memory. JSON `"api_key": "..."` was missed because the quote sits between the key and the colon. `apiKey = ...` (camel case), `?apikey=` in a URL and `Authorization: Bearer ...` were missed too. Only `NAME=value` was caught. This is acceptable as a Phase 0 net, but MS-104 must add a real scanner (gitleaks or detect-secrets) with a history scan and a planted-secret test. The current check only reads the working tree, not history. | SEC-1, NFR-5 |
| minor | `scripts/verify_setup.py:97-106` | `check_tool_settings` only checks the commit and push asks and the Codex approval and sandbox defaults. Someone could remove the `.env` deny rules, the force-push deny, `network_access = false`, or the `forbidden` force-push rule in `approvals.rules`, and verification would still pass. Add checks for these. | SEC-1, SEC-5 |
| minor | `scripts/verify_setup.py:84-87`; `scripts/sync_agents.py:56` | Only ms-reviewer and ms-security have their tool lists checked, and only for `Edit` and `Write`. Adding `NotebookEdit` to a reviewer, or web tools to any agent, would pass verification. `claude_tools` is copied into the YAML front matter without a whitelist. Suggested fix: keep an expected tool set per agent in `verify_setup.py`. | SEC-5 |
| minor | `docs/TASKS.md:24-26` | Order of work: MS-104 (secret and dependency scanning) depends on MS-103, which depends on MS-102, and MS-102 introduces the lockfile and the first dependencies. So the first dependencies would land before any scanner exists. Either run `pip-audit` (or the equivalent) and a licence report as part of MS-102's review, or move the scanning work earlier. | SEC-5, COST-2 |
| minor | `.claude/settings.json` | Nothing stops a session from being started in `bypassPermissions` mode on this repo. WORKFLOW.md:79 forbids it only as an instruction. Consider `"disableBypassPermissionsMode": "disable"` under `permissions`. I could not check the key name against the docs offline. | gate 1 |
| note | `agents/ms-data.md:4` | ms-data has WebFetch, WebSearch, Bash, Edit and Write together, which makes it the agent most exposed to prompt injection. A fetched page could tell it to run a shell command or edit a rule file. Right now only SEC-3, an instruction, stands in the way. In Phase 2, consider sending fetched content through a reviewer, or limiting ms-data's Bash use while it has web content in context. | SEC-3 |
| note | `docs/WORKFLOW.md:80-81` | Main is already pushed (PR #1 is merged), so GitHub branch protection should be in place now: pull request required and force pushes blocked. Secret scanning with push protection and Dependabot alerts are free for public repos and should be turned on. I did not check any of these (no network or `gh` use). | SEC-2, SEC-5 |
| note | `.env.example:6` | `SEC_EDGAR_USER_AGENT` will hold the owner's contact email. It is correctly kept in the untracked `.env`. Make sure it is never logged or written into dataset metadata. | SEC-1, SEC-6 |
| note | `scripts/verify_setup.py`, `scripts/sync_agents.py` | No SEC-4 issues found. subprocess calls take argument lists with no shell. There is no `eval` or pickle. Parsing uses `json`/`tomllib`. `sys.argv` is matched exactly. Link checking only tests whether paths exist (`..` can probe outside the repo, but this is a local dev tool, so no impact). The generator escapes descriptions with `json.dumps` and rejects `'''` in spec bodies. | SEC-4 |

## Checks run

| Command | Result |
| --- | --- |
| `python3 scripts/verify_setup.py` | 9 of 9 checks passed, exit 0 |
| `python3 scripts/sync_agents.py --check` | "16 generated files are current", exit 0 |
| `git rev-parse HEAD`; `git status --porcelain` | 2d9bada; clean |
| `git log --all --name-status` (list of every path ever committed) | No `.env*` other than `.env.example`, and no key or credential files. A nested `market-sentinel/` copy from 5a1f668 was later removed; its content was included in the scan. |
| `git log --all -p \| grep -E` for private keys, `gh*_`/`github_pat_`, `AKIA`, `sk-`, `xox*-`, `AIza` | 1 hit: the pattern text itself in `scripts/verify_setup.py` (not a secret) |
| `git log --all -p \| grep` for added lines assigning `api_key/secret/token/password` (values redacted) | 0 hits |
| `git log --all --format=%ae` | All 3 commits use noreply addresses |
| `git check-ignore -q --no-index` on 10 candidate secret file names | 7 not ignored (see the `.gitignore` finding) |
| In-memory test of `SECRET_PATTERNS` with 6 fake values | 1 of 6 caught (see the secret-regex finding) |
| `git config --show-origin --get-regexp 'core.hookspath\|alias'`; list of `.git/hooks` | No custom hooks or aliases |
| Read tool on `.env.example` | Allowed (relevant to the `.env` protection finding, point c) |
| Read of `.claude/settings.json`, `.codex/config.toml`, `.codex/rules/approvals.rules`, `.gitignore`, the tool lines in `agents/*.md` and `.claude/agents/*.md`, both scripts, and WORKFLOW.md:65-81 | Reviewed; results are in the findings |

## Not checked

- `.env` and any `.env.*` other than `.env.example`: deliberately not read, and I did not check whether they exist.
- Whether Claude Code's deny rules actually block `.env` (not tested, to avoid reading it), and whether `!` negation and bare `.env` patterns behave as intended. I did not consult the docs (no web use was allowed).
- Whether `Bash(git push *)` also matches a bare `git push` with no arguments. Not tested, because a test would mean running a push. The owner should confirm in a session that a bare push still prompts.
- Codex behaviour (`codex execpolicy check`, the sandbox): Codex was not run. This review is not cross-tool.
- GitHub settings (branch protection, secret scanning, Dependabot): no network or `gh` use.
- CI, lockfile and dependency licences: none exist in Phase 0.
- Primary-source advisories: no dependencies, and no web use was allowed.
