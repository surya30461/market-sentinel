# Review: MS-108

- **Verdict:** approve, for security only. I found no open blocker or major finding, and no credential in the changes. Two conditions apply:
  - At the commit prompt, the owner confirms accepting the risk of the exposed, unrevoked EODHD key (R2-1). I can only see the written record.
  - This verdict does not complete the task. Criterion 1 is open until the current notebook passes a real Colab run.
- **Role and tool:** ms-security, in Claude Code 2.1.358 (Opus 5.6), `plan` mode, read-only
- **Author tool:** Not named explicitly. The handoff says "main session", and D-018 makes Claude Code the only development tool.
- **Cross-tool review:** no. Separate session: yes; I was given only the task ID.
- **Reviewed:** branch `feat/phase1-data-preparation`, base commit ab0bca3, uncommitted.
  - 8 tracked files changed (+140/-50), plus 11 untracked files.
  - Notebook SHA-1 `cc3d83c0…` matches the handoff.
- **Security triggers:** data source and endpoint, API key, dependencies, input parsing, file access, tool permissions

## Acceptance criteria

| Criterion | Met, not met or not verified | Evidence |
| --- | --- | --- |
| 1. Run All in Colab with real data | Not met yet | The recorded run used the older notebook `c51b0a52` |
| 2. Raw values unchanged, never overwritten | Met by reading | Files open in `xb` mode, in a new folder per run |
| 3. Bad rows detected and quarantined | Met by reading | `find_problems`, `clean_prices` and their tests |
| 4. Extreme moves kept | Met by reading | Flagged, not removed |
| 5. Future rows do not change earlier values | Met by reading | The baseline uses earlier rows only; tests cover three cutoffs |
| 6. Normalization matches a hand-worked example | Met by reading | The hand-worked and flat-window tests agree with the code |
| 7. Failed download shown as unavailable | Met by reading | `check_complete` stops unless `ALLOW_PARTIAL` is set |
| 8. `metadata.json` fields | Met by reading | `build_metadata`, `export_results` |
| 9. Key and request URLs never in output, errors or files | Met for output and errors; files by reading | No leak in 22 failure cases. The recorded key exposure was outside the notebook (R2-1) |
| 10. Notebook shows samples, schema, reasons, before and after | Met by reading | Sections 2 to 5 |
| 11. Quality summary content | Met by reading | `build_quality_summary` |
| 12. No saved outputs, no tracked source data | Met | All code cells have empty outputs; Git tracks only `data/.gitkeep` under `data/` |
| 13. Offline tests, Ruff and `verify_setup.py` pass | Partly verified | Ruff and the verifier pass; I did not run pytest |

## Findings

**Round 1 findings**

| Finding | Status |
| --- | --- |
| S-1 exposed key (major) | **Closed by a recorded owner decision, not by revocation.** See R2-1 |
| S-2 Pillow advisory | Resolved: recorded in `docs/PHASE1.md`. The [advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) still lists no patched version. I agree it is unreachable here |
| S-3 licences | Resolved: all 17 packages are listed and are consistent with the installed metadata |
| S-4 EODHD terms | Resolved: the limiting phrase is in the [terms](https://eodhd.com/financial-apis/terms-conditions), and the record says the owner accepted the uncertainty |
| S-5 exports not ignored by Git | Mostly resolved. See R2-2 |
| S-6 dropped notices | Resolved: `warning` notices are counted, and their text is not shown |
| S-7 spreadsheet formulas | Resolved: the notebook says to import columns as text |

**Findings in this round**

| Severity | File and line | Problem and failure scenario | Rule |
| --- | --- | --- | --- |
| note | `docs/PHASE1.md:71-77` | **R2-1: The exposed key is still active.** Anyone who has that session's content could use the account and its quota. The record limits the impact to a free data account. Committing this file and later pushing it also tells the public that an exposed key was not revoked. **Recommended:** replace the key anyway, which removes the risk. Otherwise the owner confirms the acceptance. | SEC-2 |
| minor | `.gitignore:27-44` | **R2-2: Some licensed data can still be staged.** Exports saved under `docs/`, `tests/` or `src/` are visible to Git; the handoff discloses this. A `cache/*.tmp` file left by an interrupted write is also visible outside `data/`, which is not disclosed. The default folder is safe, the notebook warns users, and commits need approval. **Fix:** ignore `**/cache/*.tmp` and `**/runs/*/*.csv` after the exceptions, or limit the exceptions to `tests/fixtures/`. | DI-7 |
| note | `.claude/settings.json:59-64` | **R2-3: Some install forms still match no ask rule.** By pattern simulation, these are `python3.13 -m pip install`, `python3 -I -m pip install` and `.venv/bin/pip download`. The documented install command is now covered. `docs/WORKFLOW.md` already says unusual forms can be missed. **Fix:** add them under MS-101. | Approval gate 3 |

**Threat view**
- **Entry points:** EODHD responses, cached JSON, notebook settings, Colab Secrets and Python packages.
- **Trust boundaries:** notebook to EODHD, Colab to Drive, and local files to the public repository.
- **Assets:** the API key, licensed price data and `main`.
- **Mitigations confirmed:**
  - The HTTPS host is fixed and redirects are refused.
  - Symbols are strictly checked before they reach a URL or file name.
  - Response size, timeout and retries are limited.
  - Error messages are fixed text.
  - No language model is used. Source text is treated as data, though quarantined values are displayed.
  - The only `exec` is in the tests and runs the notebook file, which by default is this repository's own.

## Checks run

| Command | Result |
| --- | --- |
| `git status`, `git diff HEAD`, and a full read of the notebook and tests | Done |
| `shasum notebooks/01_data_preparation.ipynb` | `cc3d83c0…`, matches the handoff |
| In-memory probe of `download_symbol`: fake key, 22 failure types, network blocked | 0 leaks, including chained errors; only `https://eodhd.com` was addressed |
| Symbol probe with 9 hostile inputs | All rejected |
| Credential-pattern `grep` of changed and untracked files | 0 matches; the pattern detected both dummy strings |
| `git log --all -p` with specific token and private-key patterns | 0 matches |
| Email, home-path and hidden-Unicode scan of the changes | 0 matches |
| `.venv/bin/ruff check --no-cache notebooks tests` | Passed |
| `.venv/bin/ruff format --no-cache --check notebooks tests` | 5 files already formatted |
| Ruff security rules (`--select S --ignore S101`) on notebooks, tests and scripts | 8 results. The 2 in new code are a fixed HTTPS address and fixed `git check-ignore` arguments. The 6 in `verify_setup.py` are outside the lines this change adds; I did not review them |
| `python3 -B scripts/verify_setup.py` | 11 of 11 passed |
| `git check-ignore --no-index` on 10 paths | 5 ignored, 5 visible (R2-2) |
| Ask-rule simulation with 8 install commands | 4 matched, 4 did not (R2-3) |
| `.venv/bin/python -m pip check`, and installed versions against the lockfile | No broken requirements; all 17 match |
| PyPI advisory data for all 17 pins | One advisory, for Pillow |
| Lockfile hashes against PyPI for 8 single-wheel packages | All match: cycler, iniconfig, packaging, pluggy, Pygments, pyparsing, python-dateutil, tzdata |

## Not checked

- **pytest:** not run, because it writes files and this session is read-only. The 86 passes and the mutation results are the author's record.
- **Key:** I did not look for its value or test whether it still works.
- **Colab:** I did not repeat the real run, or test Secrets, Drive saving or browser download.
- **Remaining lockfile hashes:** I did not compare the other 9 packages with PyPI.
- **Colab's own packages:** not checked again; their versions are not pinned.
- **Scanners:** I used no dedicated secret or dependency scanner. My secret scans are pattern-based, and advisories came from PyPI lookups.
- **Ask rules:** simulated with ordinary wildcard matching, not tested against a live prompt.
- **Owner approvals:** I saw only the written record of the 2026-12-28 approvals and risk acceptances.

**Next action:** the owner replaces the key or confirms the acceptance (R2-1). The author fixes R2-2 or gets a recorded deferral, then repeats the Colab run. A later notebook or `.gitignore` edit needs a fresh check.
