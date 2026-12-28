# Review: MS-108

- **Verdict:** changes-requested (2 major, 6 minor, 3 notes)
- **Role and tool:** ms-reviewer, in Claude Code 2.1.358, `plan` mode
- **Author tool:** Claude Code (main session, per the handoff)
- **Cross-tool review:** no; separate session: yes
- **Reviewed:** branch `feat/phase1-data-preparation`, base commit 4d72289.
  - **Tracked changes:** 7 files, +276/-27.
  - **Untracked files:** the notebook, `docs/PHASE1.md`, `pyproject.toml`, two requirements files, four test files and eight MS-013 review files.
  - **MS-013 files:** I read the diffs of `CLAUDE.md`, `README.md`, `docs/PROGRESS.md` and `docs/TASKS.md` only for conflicts with MS-108. This verdict does not cover MS-013.

The core pipeline is sound: I found no leakage, unit or normalization error. The two major findings are a missing licence record and a key exposure with no confirmed revocation. Neither needs a change to the calculations.

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| 1. Run All on fresh Colab with real data | Not verified | Only the author's record exists. Its notebook SHA-1 prefix `c51b0a52` matches the current file. The record says the runtime had one earlier run that stopped at the missing key. |
| 2. `raw.csv` unchanged, never overwritten | Met | Tests pass. Files are opened in `xb` mode, and each run gets a new folder. See minor finding 3 on dropped notices. |
| 3. Failures detected and quarantined with a reason | Met | There is a test per failure type, and all pass. Minor findings 3 and 4 concern reporting. |
| 4. Extreme moves stay in `processed.csv` | Met | The planted-move test passes. The flag misses an exact -10% move (minor finding 5), but the row is kept. |
| 5. Future changes leave earlier values unchanged | Met | Test passes at three cutoffs, and the code uses only prior rows. |
| 6. Hand-worked match, no infinities, drops counted | Met | I checked the hand-worked arithmetic (4 and 1/√39). Tests pass. |
| 7. Failed download shown as unavailable, no synthetic substitute | Met | Tests cover nine failure replies and the partial mode. |
| 8. `metadata.json` fields | Met | Test passes, and I read `build_metadata`. |
| 9. Key and request URLs never appear in output, errors or files | Met for the notebook | Tests check output, chained errors and files. Redirects are refused. The `ms-security` verdict is still pending. Major finding 2 is an exposure outside the notebook. |
| 10. Shape, samples, schema, field reasons, before and after | Met | Inspected cells `collect-display`, `clean-display`, section 4 and `normalize-display-*`. |
| 11. Quality summary contents | Met | Inspected `build_quality_summary`. |
| 12. No saved outputs, no tracked source data | Met | All outputs are empty. Git tracks only `.gitkeep` under `data/`. |
| 13. Offline tests, Ruff and `verify_setup.py` pass | Met | Re-run; see "Checks run". |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| **1. Major** | `requirements-dev.in:2-6`, `requirements-dev.txt`, `docs/PHASE1.md:15-16` | **No dependency licence is recorded.** The change adds 5 direct and 12 transitive packages. The task lists NFR-8 and COST-1 to COST-3 as applying. Searching the documents and requirements files for "licence" or "license" finds no package licence. The handoff does not list this under "Not run" or "Open risks". **Fix:** add a table of package, version and licence. | COST-2, NFR-8 |
| **2. Major** | `docs/PHASE1.md:119-120` | **An exposed key has no recorded revocation.** The handoff says the Secrets panel showed the real key during the assisted browser session, and that the owner "is advised to replace" it. SEC-2 says an exposed secret must be revoked. If the old key is still active, anyone with that session's record can use it. **Fix:** the owner confirms the old key is revoked, and the date is recorded without the key. | SEC-2 |
| **3. Minor** | `notebooks/01_data_preparation.ipynb:335`, `:517` | **Source notices are dropped silently.** `check_rows` removes any `{"warning": ...}` row without printing, counting or storing it. I passed two price rows plus a warning and got two rows with no trace of the notice. If the source limits the history, the user never sees its explanation, yet the text says `raw.csv` is "exactly as received". Only the warning-only reply is tested. **Fix:** report the notice in the output and metadata, treat its text as untrusted, and add a test for the mixed case. | DI-3, SEC-3, TEST-1 |
| **4. Minor** | `notebooks/01_data_preparation.ipynb:710-712`, `:774`, `:818` | **An unavailable gap check is shown as "none".** This happens with `ALLOW_PARTIAL=True` and no SPY data. I removed one weekday from a stock and ran `clean-run` without SPY. It printed "Weekdays without a benchmark row ...: none", and the report held `missing_not_supplied: []`. That empty list goes into `metadata.json`, where it reads as "no gaps". The `gap_check` field and the quality summary do say unavailable or unknown. **Fix:** use `null` or "unavailable" in these places too. | FS-5 |
| **5. Minor** | `notebooks/01_data_preparation.ipynb:744`, `:136` | **An exact 10% fall is not flagged.** The setting says "10% or more", but floating-point rounding breaks the boundary. Closes of 100 to 90, 50 to 45, 200 to 180 and 10 to 9 all gave `False`, while 100 to 110 gave `True`. The error favours missing declines, which matters for a risk dataset. **Fix:** compare with a small tolerance and test both directions. | TEST-3 |
| **6. Minor** | `requirements-dev.txt:3` | **The documented install command does not match the approval prompts.** `.claude/settings.json` asks on `pip install *`, `python -m pip install *` and similar prefixes. The documented form starts with `.venv/bin/python -m pip install`, which no ask rule matches. An agent could install a package that way without the gate 3 prompt. I compared the patterns by reading and did not run an install. **Fix:** `ms-builder` adds the pattern, with an `ms-security` check. | Approval gate 3 |
| **7. Minor** | `docs/PROGRESS.md:3-5`, `:67`, `:73`; `docs/TASKS.md:100-110` | **Status documents contradict the change.** They say Phase 1 "has **not** started" and will start with MS-101. TASKS.md does not list MS-108 or mark MS-102 to MS-107 as deferred. `docs/PHASE1.md:4` explains the delay, but committing MS-108 first would publish the contradiction. **Fix:** update both files before MS-108 is marked Done. | Definition of done |
| **8. Minor** | `docs/PHASE1.md:115` | **The new lockfile has not been scanned.** The handoff discloses this, but SEC-5 requires pinning and scanning. MS-104, which would add scanning, is deferred with no date. **Fix:** run one audit, or have the owner record a deferral. | SEC-5 |
| Note | `docs/DECISIONS.md:25`, `docs/PHASE1.md:31` | D-014 says the 20 tickers are chosen in MS-201, but this task already uses a list. State whether the list is provisional. Editing D-014 itself needs gate 4 approval. | Gate 4 |
| Note | `notebooks/01_data_preparation.ipynb:405` | The cache is keyed only by symbol and dates. If a download runs before the source publishes the last day, same-day reruns reuse the incomplete answer. A gap common to all symbols appears only in the weekday list. Suggest documenting that deleting `cache` forces a fresh download. | FS-5 |
| Note | Working tree | MS-013 and MS-108 are both uncommitted on this branch. Their file lists do not overlap, so stage them by name to keep the commits separate. | WR-5 |

## Checks run

| Command | Result |
| --- | --- |
| `.venv/bin/pytest -q -p no:cacheprovider` | 76 passed (Python 3.13.14, pandas 3.1.2, NumPy 2.5.5) |
| `.venv/bin/ruff check --no-cache notebooks tests` | Passed |
| `.venv/bin/ruff format --no-cache --check notebooks tests` | 5 files already formatted |
| `python3 scripts/verify_setup.py` | 11 of 11 checks passed |
| `.venv/bin/python -m pip check` | No broken requirements |
| `shasum notebooks/01_data_preparation.ipynb` | `c51b0a527800…`, matches the handoff |
| `git diff --check` | No whitespace errors |
| In-memory probes of the notebook functions on made-up rows | Reproduced findings 3, 4 and 5. Z-scores did not change when all prices were multiplied by one factor (difference about 2e-14). |
| Pattern search for key-like values in `docs`, `notebooks` and `tests` | None found |

## Not checked

- The real Colab run, its row counts, charts and Secrets behaviour. I had no access to that run or its data.
- The test suite with Colab's package versions (pandas 2.2.3).
- The author's mutation result (16 of 17 caught).
- EODHD's current terms, limits and adjustment method, and price accuracy against a second source.
- Lockfile hashes against PyPI, known vulnerabilities, and installation on Linux.
- Google Drive saving and browser download.
- The owner's approvals dated 2026-12-28. I saw only the written record.
- A full security review, which belongs to the pending `ms-security` session.

**Next action:** the author fixes findings 1 and 3 to 8, or gets the owner's recorded deferral where noted. The owner confirms the key is revoked (finding 2). Then the whole change is reviewed again. Any notebook edit changes its hash, so the Colab run must be repeated or the difference justified.
