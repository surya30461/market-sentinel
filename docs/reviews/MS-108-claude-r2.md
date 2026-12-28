# Review: MS-108

- **Verdict:** changes-requested (1 major, 3 minor, 3 notes). The code is sound, and I found no defect in the calculations. The one major finding is missing evidence: the current notebook has never run in Colab on real data.
- **Role and tool:** ms-reviewer, in Claude Code (Opus 5.6; CLI version not checked), `plan` mode, read-only
- **Author tool:** Claude Code (main session, per the handoff)
- **Cross-tool review:** no. Separate session: yes; I received only the task ID and the file that defines it.
- **Reviewed:** branch `feat/phase1-data-preparation`, base commit ab0bca3, uncommitted.
  - **Tracked:** 8 files, +140/-50.
  - **Untracked:** 11 files, including the two round 1 reviews.
  - **Notebook:** SHA-1 `cc3d83c0…`, which matches the handoff.

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| 1. Run All on fresh Colab with real data | **Not met** for this version | The recorded run used the older notebook `c51b0a52`. `docs/PHASE1.md:126-127` and `:163` say the repeat is pending (R2-1). |
| 2. `raw.csv` unchanged, never overwritten | Met | Tests pass. Files open in `xb` mode, with a new folder per run. |
| 3. Bad rows detected and quarantined with a reason; gaps detected | Met | 11 bad-row cases plus range, duplicate and gap tests pass. |
| 4. Extreme moves kept | Met | Planted-move test passes. Exact 10% moves are now flagged in both directions. |
| 5. Future changes leave earlier values unchanged | Met | Test passes at three cutoffs. The baseline uses only earlier rows. |
| 6. Hand-worked match, no infinities, drops counted | Met | Tests pass. My separate pandas rolling calculation of `adj_close_z` for one synthetic stock agreed within 1e-12. |
| 7. Failed download shown as unavailable, no synthetic substitute | Met | Nine failure replies and partial mode are tested. |
| 8. `metadata.json` fields | Met | Test passes, and I read `build_metadata`. |
| 9. Key and request URLs never shown | Met for the notebook | Tests cover output, chained errors and files. The round 2 `ms-security` verdict is separate. |
| 10. Shape, samples, schema, field reasons, before and after | Met | Read in cells 14, 20, 21, 27, 29 and 31. |
| 11. Quality summary contents | Met | Generated and read on synthetic rows. The as-of line needs work (R2-2). |
| 12. No saved outputs, no tracked source data | Met | No outputs or execution counts. Git tracks only `data/.gitkeep` under `data/`. |
| 13. Offline tests, Ruff and `verify_setup.py` pass | Met | Re-run; see "Checks run". |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| **R2-1. Major** | `docs/PHASE1.md:42`, `:126-127`, `:163` | **There is no real-data run of the notebook under review.** Download parsing, the cache format, gap reporting and the summary changed after the recorded run. The offline tests use a fake source and a fake Colab module, so they cannot show that the current version works with real EODHD replies, Colab Secrets and Colab's display. The author discloses this, but it is an acceptance criterion and part of the Phase 1 exit gate. **Fix:** run `cc3d83c0` with Run All on a fresh Colab CPU runtime. Record the run ID, row counts, source notices and weekdays without SPY. If R2-2 changes the notebook, do that first so one run covers both. | Definition of done, TEST-5 |
| **R2-2. Minor** | `notebooks/01_data_preparation.ipynb:1330` (`build_quality_summary`) | **The as-of line can overstate how fresh a stock is.** It shows the latest date across all symbols and only the last download time. I removed the final 15 rows of one stock and gave SPY an earlier download time. The summary still said "Prices as of: close of 2026-02-27", although that stock ended on 2026-02-06. It showed 15 days "Not supplied", but not that they were the latest ones. It also hid the earlier download, which can happen when a run resumes the next day. `metadata.json` does hold the correct details. **Fix:** add a "Last date" column per symbol, show the first and last download times, and add a test with a stale stock. | FS-5, DI-2, TEST-1 |
| **R2-3. Minor** | `README.md:9`, `:83-84`; `docs/PROGRESS.md` ("Next", item 1) | **Status text contradicts the change.** The README still says "Phase 0, project setup" and calls `tests/` and `notebooks/` "Placeholders for later phases". A reader would not learn that the notebook exists. PROGRESS says to "Finish the MS-108 fixes", while the handoff lists them as finished. **Fix:** update both files and link the README to the notebook and `docs/PHASE1.md`. | Definition of done |
| **R2-4. Minor** | `.gitignore:35`; notebook line 433 (`write_cache`) | **An interrupted cache write can leave source data that Git does not ignore.** The temporary file is `<symbol>_<start>_<end>.tmp`, but the ignore rule covers only `.json`. With `OUTPUT_DIR` set to `my_data` in the repository, `git check-ignore` does not match the `.tmp` path. An interruption between writing and renaming would leave licensed prices open to `git add`. The default `data/` folder is safe. **Fix:** also ignore `**/cache/*_????-??-??_????-??-??.tmp`, and add it to the ignore test. | DI-7 |
| Note | `docs/PHASE1.md:71-77` | **Key exposure (round 1 finding 2).** The file says the owner accepted the risk and the key is not revoked. I cannot trace that to the owner, and SEC-2 has no exception. I do not count it as open, provided the owner confirms the acceptance when deciding on the commit. Replacing the key would settle it. | SEC-2, gate 4 |
| Note | Notebook line 184 | `MARKET_SENTINEL_OUTPUT_DIR` silently overrides both `OUTPUT_DIR` and `USE_DRIVE`, and the settings cell does not mention it. The chosen folder is printed, so the effect is visible. | |
| Note | `docs/PHASE1.md:145-147` | `.claude/settings.json` and `scripts/verify_setup.py` changed. The six new ask rules match in both files and only add prompts. `ms-security` should confirm them in its round 2 review. | Gate 3 |

**Round 1 `ms-reviewer` findings**

| Finding | Status now |
| --- | --- |
| 1. Licences | Resolved. The table matches the installed versions. Licence metadata agreed wherever my output showed it. |
| 2. Exposed key | Risk acceptance recorded; see the note above. |
| 3. Dropped notices | Resolved. Notices are counted, reported and tested, and their text is not shown. |
| 4. Unavailable gap check | Resolved. It now gives `None` or "unavailable". |
| 5. Exact 10% fall | Resolved, with tests in both directions. |
| 6. Install prompts | Rules added. A live prompt was not tested. |
| 7. Status documents | Mostly resolved; the rest is R2-3. |
| 8. Dependency scan | A PyPI lookup by `ms-security` is recorded. No full scanner was run, and the handoff says so. |

## Checks run

| Command | Result |
| --- | --- |
| `.venv/bin/python -m pytest -q -p no:cacheprovider` | 86 passed (Python 3.13.14, pandas 3.1.2, NumPy 2.5.5) |
| `.venv/bin/ruff check --no-cache notebooks tests` | Passed |
| `.venv/bin/ruff format --no-cache --check notebooks tests` | 5 files already formatted |
| `python3 scripts/verify_setup.py` | 11 of 11 checks passed |
| `.venv/bin/python -m pip check` and `pip list` | No broken requirements; all 17 pins match the lockfile |
| `shasum notebooks/01_data_preparation.ipynb` | `cc3d83c0…`, matches the handoff |
| `git diff --check` | No whitespace errors |
| `git check-ignore --no-index` on sample export paths | `raw.csv` ignored in `my_data/` and `notebooks/`; the cache `.tmp` file is not (R2-4). `docs/` exports are not ignored, as the handoff discloses |
| In-memory probes of notebook functions on synthetic rows | Reproduced R2-2. Dividing `adjusted_close` by 4 throughout left price z-scores unchanged |
| Pattern search for key-like values in the changed areas | No match |

## Not checked

- The real Colab run, its row counts, Google Drive saving and browser download.
- The test suite with Colab's versions (pandas 2.2.3), and the mutation result (19 of 20). Both are the author's record.
- EODHD's current terms, limits and adjustment method, and price accuracy against a second source.
- Lockfile hashes against PyPI, current advisories, and installation on Linux.
- Whether the new ask rules actually prompt.
- The owner approvals dated 2026-12-28, which I saw only as written records.
- A full security review, which belongs to the round 2 `ms-security` session.

**Next action:** the author fixes R2-2 to R2-4, then repeats the Colab run on the final notebook and records it. The whole change then needs another review. That would be the third `ms-reviewer` round, so if the author disputes any finding, the owner decides.
