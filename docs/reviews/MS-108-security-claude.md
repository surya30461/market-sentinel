# Review: MS-108

- **Verdict:** changes-requested. The notebook's key handling is sound and I found no credential in the files or Git history. S-1 (major) is still open: the real EODHD key was exposed, and nothing records that it was revoked. This verdict does not approve a commit.
- **Role and tool:** ms-security, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** not stated in the task record. The handoff names only the "main session" and its agents.
- **Cross-tool review:** no. Separate session: yes; I received only the task ID.
- **Reviewed:** branch `feat/phase1-data-preparation`, base commit 4d72289, uncommitted.
  - Seven tracked files changed: 276 insertions, 27 deletions. There are also 16 untracked files.
  - Notebook SHA-1 `c51b0a52…` matches the version named in the Colab evidence.
  - I scanned the MS-013 files for secrets but did not review them again.
- **Security triggers:** new data source and endpoint, API key, dependencies, input parsing and file access

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| 1. Run All in Colab with real data | Not verified | Author's record only (`docs/PHASE1.md:87-91`) |
| 2. Raw values unchanged, never overwritten | Met by reading; tests not rerun | Files open in exclusive mode (`"xb"`), in a new folder per run |
| 3. Bad rows detected and quarantined | Met by reading; tests not rerun | Cell 16 and its tests |
| 4. Extreme moves kept | Met by reading; tests not rerun | Flagged in cell 16, not removed |
| 5. Future rows do not change earlier values | Not verified | Left to `ms-reviewer` |
| 6. Normalization matches a hand-worked example | Not verified | Left to `ms-reviewer` |
| 7. Failed download shown as unavailable, no substitute | Met by reading; tests not rerun | `check_complete` stops unless `ALLOW_PARTIAL` is set. See S-6 for a gap in reporting |
| 8. `metadata.json` fields | Met by reading; tests not rerun | Cell 34 has source, time, terms, schema version, hashes and the synthetic flag |
| 9. Key and request URLs never in output, errors or files | Met for the notebook | My probe of 21 failure cases found no leak. The key was exposed outside the notebook (S-1) |
| 10. Notebook shows samples, schema, reasons, before and after | Met by reading | Cells 14, 20, 21, 27, 29 and 31 |
| 11. Quality summary content | Met by reading | Cell 34 |
| 12. No saved outputs, no tracked source data | Met | All 19 code cells have empty outputs; no data file is in the change |
| 13. Offline tests, Ruff and `verify_setup.py` pass | Partly verified | Ruff and `verify_setup.py` pass; I did not run pytest |

## Findings

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| **major** | `docs/PHASE1.md:119-120` | **S-1: An exposed key is not recorded as revoked.** The EODHD key was visible in the Secrets panel during an assisted browser session. The record says only that the owner "is advised to replace" it. SEC-2 says it must be revoked. Anyone with access to that session's content could use the account and its quota. The impact is limited to a free data account. **Fix:** the owner revokes the key and stores a new one with the panel hidden from any assistant. Record the date, never the value, and cite SEC-2. | SEC-2 |
| minor | `requirements-dev.txt`, `docs/PHASE1.md:115` | **S-2: Pillow 13.0.0 has a known vulnerability, and no scan was done.** [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) (CVE-2026-137940, moderate) lets a crafted image crash ImageMath. No patched release is listed. Pillow comes in through Matplotlib, and this project never uses ImageMath or opens outside images, so I judge it unreachable. PyPI lists nothing for the other 16 pins. **Fix:** record the advisory and result, and upgrade when a fix ships. | SEC-5 |
| minor | `requirements-dev.in`, `docs/DECISIONS.md` (D-008) | **S-3: Dependency licences are not recorded.** The task claims NFR-8, but no file lists them. Installed metadata and PyPI show permissive licences for all 17. **Fix:** add a short table of package, licence and reason. | COST-2, NFR-8 |
| minor | `docs/DECISIONS.md`, D-010 "Permitted" | **S-4: The terms summary leaves out a limiting definition.** The [EODHD terms](https://eodhd.com/financial-apis/terms-conditions) define a Non-Professional User as someone using the data "solely in a personal capacity for their own personal investment activities". A public educational project may not fit that. **Fix:** add the quote, then have the owner accept the risk or ask EODHD. | DI-7, COST-2 |
| minor | Notebook cell 6, `choose_output_dir`; `.gitignore:25` | **S-5: Source data can be saved where Git does not ignore it.** Only `/data/*` is ignored. Setting `OUTPUT_DIR` to a folder such as `my_data` in the repository leaves `raw.csv` open to `git add`, and this repository is public. The default path is safe. **Fix:** ignore `market_sentinel_data/` and the export file names, or refuse repository paths outside `data/`. | DI-7 |
| note | Notebook cell 9, `check_rows` | **S-6: Provider notices are dropped silently.** Rows holding only `warning` are removed without a count. If the notice explains cut-off history, the user never sees it. **Fix:** count them and report a fixed message. Do not print the provider's text. | FS-5, SEC-3 |
| note | Notebook cells 10 and 34, `to_csv_bytes` | **S-7: Source text reaches the CSV files unchanged.** A value starting with `=` in `raw.csv` or `quarantine.csv` could run as a formula in a spreadsheet. This needs a compromised source, and keeping raw values is required. **Fix:** warn users to import these columns as text. | SEC-3 |

**Threat view**
- **Entry points:** EODHD responses, cached JSON (possibly on Drive), notebook settings and Colab Secrets.
- **Trust boundaries:** notebook to EODHD, Colab to Google Drive, and local files to the public repository.
- **Assets:** the API key, licensed price data and the `main` branch.
- **Mitigations confirmed:**
  - The host is fixed, HTTPS is used and redirects are refused.
  - Symbols are checked against a strict pattern before they reach a URL or file name.
  - Downloads have a timeout, a size limit and a retry limit.
  - Errors are reduced to status codes, and the key stays out of notebook-level variables.
  - Responses are parsed as JSON only. The one `exec` is in the tests and runs this repository's own notebook.
- **Accepted by design:** EODHD documents the key only as a [URL query parameter](https://eodhd.com/financial-apis/api-for-historical-data-and-volumes), so it can appear in the provider's own logs.

## Checks run

| Command | Result |
| --- | --- |
| `git status`, `git diff HEAD` on the MS-108 documents, and a cell-by-cell notebook read | Notebook code read, except a short part of `find_problems` cut off in my output |
| In-memory probe of `download_symbol` with a fake key: 14 HTTP statuses and 7 exception types, with the network blocked | Key and `api_token` hidden in all 21 cases, including chained errors; only `https://eodhd.com` was contacted |
| Symbol probe with six hostile inputs | Five rejected; a trailing newline was safely stripped |
| Credential-pattern `grep` of changed and untracked files | 0 matches |
| Same pattern over `git log --all -p` | 7 matches, all scanner patterns or review text; no credential |
| Same pattern on two dummy strings | Both detected |
| Hidden-Unicode, home-path and email scans of changed files | 0 matches |
| `.venv/bin/ruff check --no-cache notebooks tests` | Passed |
| `.venv/bin/ruff format --no-cache --check notebooks tests` | 5 files already formatted |
| Ruff security rules (`--select S`), ignoring asserts | Two results, both reviewed: a fixed HTTPS address, and `git check-ignore` with fixed arguments |
| `python3 scripts/verify_setup.py` | 11 of 11 passed |
| `git check-ignore` on three non-default output paths | None ignored (S-5) |
| PyPI JSON for all 17 pins and for Colab's NumPy 2.4.6, pandas 2.2.3 and Matplotlib 3.10.0 | One advisory, for Pillow (S-2); no yanked release seen |

## Not checked

- **pytest:** not run, because it writes files and this session is read-only. The 76 passes are the author's record.
- **Key status:** I cannot tell whether the exposed key has been revoked, and I did not look for its value.
- **Colab:** I did not repeat the real run or test Drive saving or browser download.
- **Lockfile hashes:** I did not compare them with PyPI. The lockfile's install command does enforce them.
- **Other Colab packages:** only the three named above were checked, and Colab's versions are not pinned.
- **Scanners:** `pip-audit`, `osv-scanner` and `gitleaks` are not installed. My secret scans are pattern-based.
- **Owner approvals:** the 2026-12-28 approvals appear only in the documents; I cannot trace them to the owner.
- **Formulas and leakage logic:** left to `ms-reviewer`.

**Next action:** the owner revokes the EODHD key and confirms it. The author then records that, resolves S-2 to S-5 or gets an owner decision on them, and requests a second review.
