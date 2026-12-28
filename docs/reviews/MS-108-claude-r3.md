# Review: MS-108

- **Verdict:** approve (no blocker or major; 2 minor, 5 notes). This does not approve the commit, and the owner should confirm the exposed-key risk first (see the SEC-2 note).
- **Role and tool:** ms-reviewer, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** Claude Code (main session, per the handoff and D-018)
- **Cross-tool review:** no. Separate session: yes, given only the task ID and file.
- **Reviewed:** branch `feat/phase1-data-preparation`, base commit ab0bca3, uncommitted
  - **Tracked:** 9 files, +178/-54
  - **Untracked:** 13 files
  - **Notebook:** SHA-1 `42f4fe3b…`, which matches the handoff and the recorded Colab run

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| 1. Run All on fresh Colab with real data | Met, on the author's record | `docs/PHASE1.md:124-139` records run `20261228T054911Z_18f7339f` for this exact notebook. I could not repeat it. Its 250 rows per symbol equal my count of trading days in the default date range. |
| 2. `raw.csv` unchanged, never overwritten | Met | Tests pass; files open in `xb` mode in a new folder per run. |
| 3. Bad rows and gaps detected, nothing repaired silently | Met | Tests pass for each failure type. Finding 2 concerns the summary wording. |
| 4. Extreme moves kept | Met | Planted-move tests pass. |
| 5. Future rows do not change earlier values | Met | Test passes at three cutoffs; the baseline uses earlier rows only. |
| 6. Hand-worked match, no infinities, drops counted | Met | Tests pass. My separate pandas calculation for three fields agreed within 1e-12. |
| 7. Failed download shown as unavailable | Met | Nine failure replies and partial mode are tested. |
| 8. `metadata.json` fields | Met | Test passes; `build_metadata` read. |
| 9. Key and request URLs never shown | Met for the notebook | Tests cover output, chained errors and files. The round 3 `ms-security` verdict is separate. |
| 10. Shape, samples, schema, reasons, before and after | Met | Cells 14, 20, 21, 27, 29 and 31. |
| 11. Quality summary contents | Met | Generated and read on synthetic data. |
| 12. No saved outputs, no tracked source data | Met | All code cells are empty of outputs; Git tracks only `data/.gitkeep` under `data/`. |
| 13. Offline tests, Ruff and verifier pass | Met | Re-run; see "Checks run". |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| 1. Minor | `notebooks/01_data_preparation.ipynb:1323`, `:1348` | **The summary does not say when the whole dataset is stale.** I removed the last 15 rows from every symbol. The summary said "All symbols end on the same date, 2026-02-06", although data was requested to 2026-02-27. It never shows the requested end date. The 15 missing days appear only in a list that "should be market holidays". **Fix:** show the requested end date and warn when weekdays after the last date are missing. Add a test. | FS-5, TEST-1 |
| 2. Minor | `notebooks/01_data_preparation.ipynb:1301`, `:1404` | **The stated limit of the gap check is too narrow.** I removed 2026-01-09 from SPY and SYNA but kept it in SYNB. SYNA showed 0 days "Not supplied". The text says only a day missing from *every* symbol goes undetected, but any day missing from SPY is left out of the per-stock counts. The day does appear in the weekday list, and `metadata.json` lists it for SYNB. **Fix:** correct the wording and report `not_in_benchmark` in the summary. | DI-3 |
| Note | `docs/PHASE1.md:71-77` | **The exposed EODHD key is still active.** I see only a written record that the owner accepted this, and SEC-2 has no exception. The owner should confirm it at the commit prompt. Replacing the key would settle it. | SEC-2 |
| Note | `docs/DECISIONS.md:69-72` | The owner's acceptance of the uncertain EODHD terms is also visible to me only as a record. Confirm it at the same time. | DI-7 |
| Note | `processed.csv` schema (notebook cell 34) | Availability is described in the metadata, not stored per row. The handoff discloses this. Phase 2 needs a real availability time before any join. | DI-4 |
| Note | `docs/PROGRESS.md:32-36`, `:101-108` | The first "In progress" bullet still leads with the round 2 finding, and the log omits the final Colab run. Update both when recording this review. | Definition of done |
| Note | `docs/WORKFLOW.md:105-106` | It still says MS-101 will add a rule for the tool chosen in D-008. D-008 now chooses pip, not uv, and six rules were added. Update it under MS-101. | |

**Round 2 `ms-reviewer` findings**

| Finding | Status |
| --- | --- |
| R2-1. No real run of the current notebook | Resolved on the author's record; the SHA-1 matches. |
| R2-2. Freshness of each stock | Resolved with tests. Finding 1 is the remaining whole-dataset case. |
| R2-3. Status text | Resolved in the README; mostly resolved in PROGRESS. |
| R2-4. Cache `.tmp` files visible to Git | Resolved and tested. CSV files in run folders are now ignored under `docs/` and `tests/` too. |

## Checks run

| Command | Result |
| --- | --- |
| `.venv/bin/python -m pytest -q -p no:cacheprovider` | 88 passed (Python 3.13.14, pandas 3.1.2, NumPy 2.5.5) |
| `.venv/bin/ruff check --no-cache notebooks tests` | Passed |
| `.venv/bin/ruff format --no-cache --check notebooks tests` | 5 files already formatted |
| `python3 -B scripts/verify_setup.py` | 11 of 11 passed |
| Comparison of the new ask rules in the settings and verifier | All six are in both |
| `.venv/bin/python -m pip check` and `pip list` | No broken requirements; all 17 pins match |
| Installed licence metadata against `docs/PHASE1.md` | Consistent for all 17 packages |
| `git check-ignore --no-index` on 7 sample paths | Run-folder CSV and cache `.tmp` files ignored; `tests/fixtures/raw.csv` stays visible |
| `git diff --check` | No whitespace errors |
| Pattern search for key-like values in notebooks, tests, docs, README and `pyproject.toml` | No match |
| In-memory probes on synthetic rows | Reproduced findings 1 and 2; confirmed the z-scores |

## Not checked

- The Colab run itself, Google Drive saving and browser download.
- The 88 passes with Colab's versions (pandas 2.2.3), the 13 failures on an older notebook, and the mutation results. These are the author's record.
- EODHD's current terms, its adjustment method, and prices against a second source.
- Lockfile hashes against PyPI, current advisories, and installation on Linux.
- Whether the new ask rules prompt in a live session.
- The owner approvals dated 2026-12-28, beyond the written records.
- A full security review, which belongs to the round 3 `ms-security` session.

**Next action:** record this review and the round 3 `ms-security` verdict, then ask the owner for the commit decision and the two confirmations above. Findings 1 and 2 can be deferred to a tracked task. Fixing them now would change the notebook, so it would need a new Colab run and another review.
