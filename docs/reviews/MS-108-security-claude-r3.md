# Review: MS-108

- **Verdict:** approve, for security only. I found no open blocker or major finding, and no credential in the changes. **One condition:** at the commit prompt, the owner confirms accepting the risk of the exposed, unrevoked EODHD key (R3-1), or replaces the key. I can see only the written record of that acceptance.
- **Role and tool:** ms-security, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** the handoff says "main session". D-018 makes Claude Code the only development tool.
- **Cross-tool review:** no. Separate session: yes; I received only the task ID and its file.
- **Reviewed:** branch `feat/phase1-data-preparation`, base commit ab0bca3, uncommitted.
  - 9 tracked files changed (+178/-54), plus 13 untracked files.
  - Notebook SHA-1 `42f4fe3b…` matches the handoff and the recorded Colab run.
- **Security triggers:** new data source and endpoint, API key, dependencies, input parsing, file access, tool permissions

## Acceptance criteria

"By reading" means I read the code and its tests but did not run pytest.

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| 1. Run All in Colab with real data | Not verified; recorded as passed | `docs/PHASE1.md:124-139` records run `20261228T054911Z_18f7339f` on this notebook version |
| 2. Raw values unchanged, never overwritten | Met by reading | Files open in `xb` mode, in a new folder per run |
| 3. Bad rows detected and quarantined | Met by reading | `find_problems`, `clean_prices` |
| 4. Extreme moves kept | Met by reading | Flagged, not removed |
| 5. Future rows do not change earlier values | Met by reading | `trailing_z` uses earlier rows only, and the notebook checks itself |
| 6. Normalization matches a hand-worked example | Not verified | Left to `ms-reviewer` |
| 7. Failed download shown as unavailable | Met by reading | `check_complete` stops unless `ALLOW_PARTIAL` is set |
| 8. `metadata.json` fields | Met by reading | `build_metadata`, `export_results` |
| 9. Key and request URLs never in output, errors or files | Met for errors by probe; output and files by reading | No leak in 26 failure cases. The recorded exposure was outside the notebook (R3-1) |
| 10. Notebook shows samples, schema, reasons, before and after | Met by reading | Sections 2 to 5 |
| 11. Quality summary content | Met by reading | `build_quality_summary` |
| 12. No saved outputs, no tracked source data | Met | All 19 code cells have no output or execution count. No CSV file appears in Git history |
| 13. Offline tests, Ruff and `verify_setup.py` pass | Partly verified | Ruff and the verifier pass; I did not run pytest |

## Findings

**Round 2 findings**

| Finding | Status |
| --- | --- |
| R2-1 exposed key | Risk acceptance recorded, key not revoked. See R3-1 |
| R2-2 licensed data could be staged | Resolved for the notebook's own output: run-folder CSVs and cache `.json` and `.tmp` files are now ignored, including under `docs/`, `tests/` and `src/`. See R3-2 for copied files |
| R2-3 install forms with no ask rule | Deferred to MS-101 and recorded in `docs/PROGRESS.md`. See R3-3 |

**Findings in this round**

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| note | `docs/PHASE1.md:71-77` | **R3-1: The exposed key is still active.** Anyone with that browser session's content could use the account and its quota. The recorded impact is limited to a free data account. Pushing this file would also tell the public that an exposed key was not revoked. This was major in round 1; it is a note now only because an owner decision is recorded. **Recommended:** replace the key before any push, then update the record. Otherwise the owner confirms the acceptance. | SEC-2 |
| note | `.gitignore:37-45` | **R3-2: Copied exports can still be staged.** A CSV copied by hand to `docs/`, `tests/` or `src/`, such as `docs/processed.csv`, is visible to Git. These exceptions keep test fixtures visible, and commits need approval. **Fix (optional):** limit the CSV exception to `tests/fixtures/`. | DI-7 |
| note | `.claude/settings.json:59-64` | **R3-3: Some install forms still match no ask rule.** By simulation, these are `python3.13 -m pip install`, `python3 -I -m pip install` and `.venv/bin/pip download`. The six new rules only add prompts, and they cover the documented install command. **Fix:** follow up under MS-101, as recorded. | Approval gate 3 |

**Threat view**
- **Entry points:** EODHD responses, cached JSON (possibly on Drive), notebook settings, Colab Secrets and Python packages.
- **Trust boundaries:** notebook to EODHD, Colab to Drive, and local files to the public repository.
- **Assets:** the API key, licensed price data and `main`.
- **Mitigations confirmed:**
  - The HTTPS host is fixed, and redirects are refused.
  - Symbols are strictly checked before they reach a URL or file name.
  - Response size, timeout, retries and server-requested waits are limited.
  - Errors are reduced to status codes and fixed text.
  - Provider notices are counted, but their text is never shown.
  - No language model is used, so source text cannot steer one through this notebook. An agent that reads exported rows must still treat them as data (SEC-3).
  - The only `exec` is in the tests. It runs this repository's notebook unless a test variable names another copy.
- **Accepted by design:** the API takes the key in the URL query, so the provider's own logs can hold it.

## Checks run

| Command | Result |
| --- | --- |
| `git status`, `git diff`; full read of the notebook code, `tests/conftest.py` and `test_notebook_run.py` | Done |
| `shasum notebooks/01_data_preparation.ipynb` | `42f4fe3b…`, matches the handoff |
| In-memory probe of `download_symbol`: fake key, 26 failure cases, network blocked | 0 leaks, including chained errors; only `https://eodhd.com` was addressed |
| Redirect probe through the real `open_url`, with a faked 302 reply | Not followed; one request, to `eodhd.com` |
| Symbol probe with 12 hostile inputs | All rejected |
| Credential-pattern `grep` of all changed and untracked files | 0 matches |
| Same pattern over `git log --all -p` | 0 matches |
| Same pattern on two dummy strings | Both detected |
| Email, home-path and hidden-Unicode scan of the changes | 0 matches |
| `.venv/bin/ruff check --no-cache notebooks tests` | Passed |
| `.venv/bin/ruff format --no-cache --check notebooks tests` | 5 files already formatted |
| Ruff security rules (`--select S --ignore S101`) on notebooks and tests | 2 results, both reviewed and harmless: a fixed HTTPS address and fixed `git check-ignore` arguments |
| `python3 -B scripts/verify_setup.py` | 11 of 11 passed |
| `.venv/bin/python -m pip check` | No broken requirements |
| PyPI lookup for all 17 pins, with TLS verification on | Every lockfile hash is on PyPI, installed versions match and none is yanked. One advisory, for Pillow. My first attempt failed on a missing local certificate bundle; I repeated it with the system bundle |
| [Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) | Moderate, no patched version listed. It affects ImageMath, which this project does not call, so I agree it is unreachable |
| [EODHD terms](https://eodhd.com/financial-apis/terms-conditions), read through a summarising tool | Private, non-commercial use is allowed; redistribution and display are prohibited. This is consistent with D-010 |
| `git check-ignore --no-index` on 11 sample paths | Run-folder CSVs and cache files ignored; R3-2 confirmed |
| Ask-rule simulation with 7 install commands | 4 matched, 3 did not (R3-3) |
| `git diff --check` | No whitespace errors |

One of my scan commands was blocked by the `.env` hook because it contained a `.env` file pattern. I removed that part and did not search Git history for `.env` files by name.

## Not checked

- **pytest:** not run, because it writes files and this session is read-only. The 88 passes and the mutation results are the author's record.
- **Key:** I did not look for its value or test whether it still works.
- **Colab:** I did not repeat the real run. Drive saving and browser download are untested, as the handoff says.
- **Colab's own packages:** not checked for advisories this round; their versions are not pinned (SEC-5, disclosed).
- **Scanners:** I used no dedicated secret or dependency scanner. My secret scans are pattern-based.
- **Two test files:** I only searched `test_collection_and_cleaning.py` and `test_normalization.py` for risky calls and key handling.
- **Ask rules:** simulated with ordinary wildcard matching, not tested against a live prompt.
- **Owner approvals:** I saw only the written record of the 2026-12-28 approvals and risk acceptances.

**Next action:** the owner replaces the key or confirms the acceptance (R3-1) when deciding on the commit. R3-2 and R3-3 do not block it. Any later change to the notebook, `.gitignore`, dependencies or permissions needs a fresh security check.
