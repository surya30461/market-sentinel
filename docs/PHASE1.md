# Phase 1: Data preparation

Task record for MS-108. The owner approved the Phase 0 exit, this scope and
the plan on 2026-12-28.

## Task

| Item | Value |
| --- | --- |
| ID and status | MS-108, In review |
| Goal | A clean, normalized daily stock dataset for later anomaly detection and risk analysis |
| Lead owner | `ms-builder` (notebook file); other agents supply the parts listed below |
| Needs | D-008, D-009, D-010 and D-019, all Accepted |
| Requirements | FR-1 and FR-2 (partly), NFR-2 to NFR-6, NFR-8 |
| Main rules | DI-1 to DI-7, FS-5, SEC-1, SEC-4, TEST-1 to TEST-5, COST-1 to COST-3 |

## Scope

One notebook, `notebooks/01_data_preparation.ipynb`, with six sections: Setup,
Collection, Cleaning, Field selection, Normalization, Export.

- **Source:** EODHD free plan, past year of daily data (D-010).
- **Symbols (configurable):** AAPL MSFT NVDA AMZN GOOGL META JPM V JNJ UNH XOM CVX PG KO
  WMT HD CAT BA DIS PFE, plus SPY as the benchmark. The owner approved these 21 for
  Phase 1 (2026-12-27/28), ahead of MS-201. D-014 is unchanged.
- **Fields:** date, symbol, adjusted open, high, low and close, and volume. Raw prices are
  scaled by `adjusted_close / close`, so all four share one adjustment (DI-5).
- **Normalization:** per stock, `(today - mean) / standard deviation`, both taken from the
  previous 20 rows; today is excluded. Volume is log-transformed first. No clipping and
  no filling. The first 20 rows per stock are dropped and counted.
- **Exports:** `raw.csv`, `processed.csv`, `quarantine.csv`, `metadata.json`,
  `quality_summary.md`.
- **API key:** Colab Secret `EODHD_API_KEY`. **Google Drive:** optional, off by default.

**Out of scope:** feature engineering, model training, dashboard, database, Docker, and
the deferred foundation tasks MS-102 to MS-107.

## Acceptance criteria

| No. | Criterion | Checked by |
| --- | --- | --- |
| 1 | Run All finishes on a fresh Colab CPU runtime with real data | Colab checklist |
| 2 | `raw.csv` holds the source values unchanged; cleaning never overwrites it | Test |
| 3 | Missing values, duplicates, wrong types, impossible prices and date gaps are detected; failing rows go to `quarantine.csv` with a reason, and nothing is repaired silently | Test per failure type |
| 4 | Genuine extreme moves stay in `processed.csv` (after each stock's 20-row warm-up) | Test with a planted extreme move |
| 5 | Changing future rows leaves earlier normalized values unchanged | Test |
| 6 | Normalized values match a hand-worked example; a zero standard deviation never gives an infinite value; dropped rows are counted | Test |
| 7 | A failed or missing download is shown as unavailable; synthetic data never replaces real data | Test |
| 8 | `metadata.json` has every DI-2 field, plus adjustment, currency, package versions and synthetic flag | Test |
| 9 | The key and request URLs never appear in output, errors or files | Test and `ms-security` |
| 10 | The notebook shows shape, samples, schema, a reason per field, and values before and after normalization | Inspection |
| 11 | The quality summary states counts, how date gaps were checked, survivorship bias and the educational-use disclaimer | Inspection |
| 12 | The notebook has no saved outputs and no source data is tracked by Git (DI-7) | Inspection of the diff |
| 13 | Tests run offline on labelled synthetic data; Ruff and `scripts/verify_setup.py` pass | Commands |

## Known limits

- **Survivorship bias:** the symbols are large companies today, chosen with hindsight.
  Results do not describe the whole market or companies that failed (ML-8).
- One year is about 250 rows per stock, before the 20-row warm-up is dropped.
- Adjusted prices are as of the download date; later dividends or splits change them.
- Adjusted prices include dividends. The Phase 4 label (D-017) needs split-only
  adjustment, so `processed.csv` cannot supply it directly.
- 21 symbols need at least 21 calls, above the daily 20. Whether the welcome calls cover
  the extra call is not stated, so the notebook must handle HTTP 402 clearly.
- EODHD's terms do not address educational use or cloud storage. Keep any Drive folder
  private, and do not share a notebook that shows the data. Whether this project fits
  their Non-Professional User definition is unconfirmed. The owner accepted that on
  2026-12-28 and will keep the data private (D-010).

## API key exposure (SEC-2): risk accepted by the owner

The Secrets panel showed the real EODHD key during the assisted browser session on
2026-12-28, outside the notebook. SEC-2 asks for the key to be revoked. The owner was
asked to reply "key replaced" or "I accept the risk" and chose to accept the risk the same
day. **The key has not been revoked.** This is a one-time exception for this key on a free
data account; SEC-2 itself is unchanged. The key is in no project file.

## Dependencies

Versions are pinned in `requirements-dev.txt` for local checks. Colab uses its own
versions. Licences come from installed package metadata, read 2026-12-28 (COST-2, NFR-8).

| Package | Version | Licence | Why |
| --- | --- | --- | --- |
| numpy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | Direct: numeric work |
| pandas | 3.1.2 | BSD-3-Clause | Direct: tables and CSV |
| matplotlib | 3.11.2 | Matplotlib licence (PSF-based) | Direct: charts |
| pytest | 9.2.0 | MIT | Direct: tests |
| ruff | 0.17.8 | MIT | Direct: lint and format |
| contourpy | 1.4.0 | BSD-3-Clause | Used by matplotlib |
| cycler | 0.12.1 | BSD | Used by matplotlib |
| fonttools | 4.69.1 | MIT | Used by matplotlib |
| kiwisolver | 1.5.1 | Modified BSD | Used by matplotlib |
| pillow | 13.0.0 | MIT-CMU | Used by matplotlib |
| pyparsing | 3.3.4 | MIT | Used by matplotlib |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | Used by matplotlib and pytest |
| python-dateutil | 4.0.0 | BSD-3-Clause | Used by matplotlib and pandas |
| tzdata | 2026.6 | Apache-2.0 | Used by python-dateutil |
| iniconfig | 2.3.1 | MIT | Used by pytest |
| pluggy | 1.7.0 | MIT | Used by pytest |
| Pygments | 2.21.1 | BSD-2-Clause | Used by pytest |

**Known vulnerabilities (SEC-5):** on 2026-12-28 `ms-security` looked up all 17 pins in
PyPI's advisories. This was a lookup, not a full scanner run. One result: Pillow 13.0.0,
[GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) (moderate), with
no fixed release listed. It was judged unreachable, because the project never uses
ImageMath or opens outside images. Upgrade Pillow when a fix is released.

## Agents

| Agent | Role in MS-108 | Result |
| --- | --- | --- |
| `ms-planner` | Decisions and this record | Done: D-008, D-009, D-010, D-019 |
| `ms-data` | Collection, cleaning, export, quality summary | Done; fixed 5 minor findings from `ms-ml` and `ms-tester` |
| `ms-ml` | Field reasons, normalization, leakage check | Done |
| `ms-builder` | Local check environment (assembly was done by `ms-data` and `ms-ml`) | Done |
| `ms-tester` | Tests, and a full run on labelled synthetic data | Done: 88 cases pass; 22 of 23 mutations caught, the other judged equivalent |
| `ms-reviewer` | Independent review in a separate read-only session | Rounds 1 and 2: changes-requested; round 3: approve (`docs/reviews/MS-108-claude.md`, `-r2.md`, `-r3.md`) |
| `ms-security` | Key handling and new endpoint, in a separate read-only session | Round 1: changes-requested; rounds 2 and 3: approve (`docs/reviews/MS-108-security-claude.md`, `-r2.md`, `-r3.md`) |

`ms-risk` is not used: this phase has no risk formula or target.

## Colab verification

Final notebook (SHA-1 `42f4fe3b`), run `20261228T054911Z_18f7339f`, 2026-12-28, on a new
free CPU runtime after the earlier session was ended. An earlier version (`c51b0a52`) ran
the same day with the same row counts and the same raw content hash prefix (`18f7339f`).

| Check | Result |
| --- | --- |
| Setup imports on a fresh CPU runtime | Pass: Python 3.13.18, nothing to install |
| The key is read from Colab Secrets and never shown by the notebook | Pass, once the owner turned on Notebook access. Without the key or access, an earlier run stopped with instructions |
| All 21 symbols download, or each failure is reported | Pass: 250 rows for each symbol. Both runs made 21 calls the same day, so calls above 20 were accepted |
| Source notices are reported | Pass: one notice was reported for each of the 21 symbols. Their text is not shown, by design |
| Run All finishes without manual edits | Pass |
| Results | 5250 raw, 0 copies, 0 quarantined, 5250 clean, 420 warm-up, 4830 processed; 0 dates missing against SPY; all symbols end on 2026-12-24; 11 moves of 10% or more after cleaning, 10 in `processed.csv`; leakage self-check passed |
| All five export files are created | Pass. Downloaded afterwards as one zip; the CSV and summary hashes match `metadata.json`. The `DOWNLOAD_FILES` setting was not tried |
| Optional Drive saving works when turned on | Not run |

## Handoff

```text
Task:        MS-108
From -> To:  main session -> ms-reviewer, ms-security (round 3)
Status:      ready
Changed:     notebooks/01_data_preparation.ipynb, docs/PHASE1.md, docs/DECISIONS.md,
             docs/ARCHITECTURE.md, docs/ROADMAP.md, docs/TASKS.md, docs/PROGRESS.md,
             README.md, docs/reviews/MS-108-*, .gitignore, .claude/settings.json,
             scripts/verify_setup.py, pyproject.toml, requirements-dev.in,
             requirements-dev.txt, tests/conftest.py,
             tests/data_quality/test_collection_and_cleaning.py,
             tests/ml_validation/test_normalization.py, tests/integration/test_notebook_run.py
Evidence:    Round 1 findings: licences, advisory, terms, key decision and status documents
             recorded; notices, gap check, exact 10% moves, cache note, text import and
             output folder warning fixed in the notebook; Git ignore rules added; six install
             ask rules added to the settings and to the verifier's baseline (owner approved)
             Notebook SHA-1 42f4fe3b
             pytest -q: 88 passed with pandas 3.1.2, and 88 passed with Colab's versions
             (pandas 2.2.3); 13 fail on an older notebook copy, as expected
             Mutations: 22 of 23 caught, the other judged equivalent
             ruff check and format --check on notebooks tests: passed
             python3 scripts/verify_setup.py: 11 of 11; it fails if a new ask rule is removed
             Real Colab run of this notebook: 20261228T054911Z_18f7339f, passed; see "Colab
             verification"
             Round 2 findings: per-symbol last date, cache .tmp and run-folder CSV ignore
             rules, README and PROGRESS updated
Not run:     Google Drive saving, the DOWNLOAD_FILES setting, full dependency scanner (PyPI lookup only),
             comparison of prices with a second source, a live check that the new ask rules
             prompt
Assumptions: EODHD's documented adjustment of prices and volume is correct; its notices use a
             "warning" field
Open risks:  SEC-2: key not revoked; risk accepted by the owner.
             DI-7: terms uncertainty accepted by the owner; data stays private.
             Exported CSVs in run folders are ignored by Git everywhere in the repository.
             SEC-5: Colab's versions are recorded per run, not pinned.
             DI-4: availability is a metadata note, not a column.
             Codex rules lack the same install prompts (Codex is not in use, D-018).
Next action: None for MS-108; both round 3 reviews approved. Follow-up is MS-109
```
