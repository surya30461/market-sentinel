# Phase 2: Model development

Task record for MS-111. The owner approved the Phase 1 exit, this scope and the plan on
2026-12-29.

## Scope

One Google Colab notebook, `notebooks/02_Model_Development.ipynb`. It loads the Phase 1
files, splits them by time, explores the training data, selects features, trains and tunes an
Isolation Forest, evaluates it, assesses observed risk, saves the results and looks up a symbol.

- **Colab only.** The owner asked for no local installs, training, testing or dataset access.
  The notebook runs its own 12 self-tests on made-up data before it loads real data.
- **Risk score:** an experimental baseline (D-021).
- **Out of scope:** the FR-11 forecast, an API, an interface and new data downloads.

## First complete Colab run (result of record)

Run `20261229T235319Z_model_1490c598`, started from Chrome with owner approval; the owner
uploaded the data. Python 3.13.18, NumPy 2.4.6, pandas 2.2.3, SciPy 1.16.3,
scikit-learn 1.6.1, joblib 1.6.0. Result fingerprint: `c6b32697fdf59550`.

| Check | Result |
| --- | --- |
| Self-tests | 12 of 12 passed |
| Phase 1 file checks | Passed (data as of 2026-12-24) |
| Split by date | 161 training, 34 validation, 35 test |
| Features kept | ret_z, gap_z, range_z, vol_ratio, adj_close_z, volume_z, volume_change |
| Tuning | 27 settings tried; 300 trees, 1,024 samples and all features chosen |
| Test days flagged | 4.43% |
| Made-up shocks caught in the test period | Model 58.47%, simple rule 58.33% |
| VaR breaches | 92 of 1,380 stock-days: 6.7%, 90% range 4.7% to 9.0%, 5% expected |
| VaR frequency test | 2 of 20 stocks below p = 0.05 (NVDA, JPM); independence: none |
| Risk levels | 4 Low, 10 Moderate, 7 High (20 stocks and SPY) |
| Reload and retrain | Identical scores |

**Conclusion (ML-4):** the model does not meaningfully beat the simple rule overall. It stays
an experiment and is not released as an improvement. It caught more volatility bursts; the
rule caught more unusually wide price ranges.

## Test period use (ML-5)

| Date | Run | Reason |
| --- | --- | --- |
| 2026-12-29 | `20261229T235319Z_model_1490c598` | First complete run |

## Known limits

- About one year and 20 large companies chosen with hindsight (ML-8).
- No true labels: detection rates describe made-up shocks, not real events.
- Phase 1 already displayed data from the test period, so it was not entirely unseen.
- Risk levels are relative to these stocks and the training period. Low is not risk-free.
- A notebook that has been run contains licensed price data. Never commit or share its outputs.

## Agents

| Agent | Contribution |
| --- | --- |
| `ms-data` | Drafted the loader; stopped before it reported test results |
| `ms-builder` | Drafted the symbol lookup and checked it on made-up inputs |
| `ms-risk` | Drafted the risk measures, score, VaR check and hand-worked examples |
| `ms-ml` | Drafted the split, features, model and tuning |
| `ms-tester` | Drafted the self-tests |
| Main session | Assembled the notebook, ran it in Colab and wrote this record |

## Handoff

```text
Task:        MS-111
From -> To:  main session -> ms-reviewer, ms-security
Status:      ready
Changed:     notebooks/02_Model_Development.ipynb, docs/PHASE2.md, docs/DECISIONS.md,
             docs/ROADMAP.md, docs/TASKS.md, docs/PROGRESS.md, README.md,
             aidlc-docs/aidlc-state.md
Evidence:    the Colab run above. The committed notebook is the version that ran, with
             outputs and Colab metadata removed
Not run:     separate-session reviews (D-018), Google Drive mode, a second comparison run
Assumptions: Phase 1 data is correct, apart from its known limits
Open risks:  ML-4 (no gain over the simple rule), ML-7 (few VaR test days),
             TEST-1 (tests are inside the notebook, not in tests/),
             8 Ruff style findings and Ruff formatting are open
Next action: review MS-111 in separate read-only sessions
```

# Version 2: Model improvement (MS-112)

The owner approved the plan and the decision rule on 2026-12-29, before any Version 2 result.
Notebook: `notebooks/03_Model_Improvement.ipynb`. Version 1 is kept unchanged.

## Decision rule

| Result | Decision |
| --- | --- |
| Significantly better | Adopt Version 2; keep Version 1 for rollback |
| Similar | Retain Version 1 for simplicity |
| Worse | Retain Version 1 |

"Significantly better" is a fixed rule, not a statistical test. On validation, at a 5% alert rate,
Version 2 must gain at least 5 points on average and 10 on volatility, lose no more than 5 on
any shock type, be better in all 3 training folds and at least 4 of 5 seeds, and beat both
Version 1 on shock types not used for tuning and the Z-score detector.

## First complete Colab run

Run on 2026-12-29 with the same library versions as Version 1. Result fingerprint:
`1c11f5c3f353fc6f`. All 30 self-tests passed, Version 1 was rebuilt with identical scores, and
the saved Version 2 model reloaded and retrained with identical scores.

| Made-up shocks caught, validation | Version 1 | Version 2 |
| --- | --- | --- |
| Average | 58.33% | 76.08% |
| Volatility | 21.67% | 77.00% |
| Volume | 69.00% | 65.00% |
| Shock types not used for tuning | 35.89% | 43.56% |

- **Version 2:** 50% Isolation Forest and 50% Z-score detector, with the Version 1 features plus
  `atr_z`. The Isolation Forest settings did not change (300 trees, 1,024 samples, all features).
- **Average gain:** 17.7 points, rough 90% range 15.2 to 19.9. Better in 3 of 3 folds and 5 of 5 seeds.
- **Other detectors:** Version 2 forest alone 74.58%, Z-score detector 71.50%, Version 1 simple
  rule 62.83%.
- **VaR:** no alternative qualified on the training dates, so the Version 1 method stays.
- **Risk levels:** 8 Low, 6 Moderate, 7 High (20 stocks and SPY). Weights and cutoffs did not change.
- **Search size (ML-8):** 348 model fits, 12 settings and 5 hybrid weights.

**Result:** all seven checks passed. Version 2 is adopted as the experimental detector (D-022).

## Limits of this result

- Validation dates were already used for Version 1, and the old test period was already seen. It was
  recalculated for reference only and changed no choice (ML-5).
- A final test needs new data after 2026-12-24, ideally at least 60 trading days.
- Volume detection fell by 4 points. Volume that stays high for several days is almost never caught
  (Version 1 6.3%, Version 2 4.3%).
- On the shock types not used for tuning, the Version 2 forest alone did better (47.2%) than the
  hybrid. The weight was chosen on the training folds and was not changed afterwards.
- `atr_z` resembles the made-up volatility shocks, so the volatility gain may be smaller on real events.

## Agents

| Agent | Contribution |
| --- | --- |
| `ms-ml` | Drafted the features, detectors, tuning, comparison and decision rule code |
| `ms-risk` | Drafted the VaR comparison and the Version 2 risk table |
| `ms-tester` | Drafted 18 new self-tests |
| `ms-reviewer` | Pre-check of the assembled notebook: 5 minor findings, all fixed before the run |
| Main session | Design, loading, Version 1 rebuild, saving, assembly and this record |

## Handoff

```text
Task:        MS-112
From -> To:  main session -> ms-reviewer, ms-security
Status:      ready
Changed:     notebooks/03_Model_Improvement.ipynb, docs/PHASE2.md, docs/DECISIONS.md,
             docs/TASKS.md, docs/PROGRESS.md, README.md, aidlc-docs/aidlc-state.md
Evidence:    the Colab run above. The committed notebook is the file uploaded to Colab for that
             run, before it had any outputs
Not run:     separate-session reviews (D-018), Google Drive mode, a second comparison run
Assumptions: Phase 1 data is correct, apart from its known limits
Open risks:  ML-5 (no unseen test data), ML-8 (search size), TEST-1 (tests are inside the
             notebook, not in tests/), Ruff style and formatting are open
Next action: review MS-111 and MS-112 in separate read-only sessions
```

# Charts of both versions (MS-113)

The owner approved the plan on 2026-12-31. Notebook 03 gained a Part 3 with four sections:
Version 1, Version 2, Version 1 against Version 2, and the final assessment. It adds 57 cells
after the run summary. The 48 earlier cells are unchanged, and nothing is trained again.

## Colab run

Run on 2026-12-31, started by the main session from Chrome; the owner chose the data files.

| Check | Result |
| --- | --- |
| Cells | All finished, no errors |
| Earlier self-tests | 30 of 30 passed |
| Chart self-tests | 10 of 10 passed |
| Result fingerprint | `1c11f5c3f353fc6f`, the same as the first MS-112 run |
| Models, fit cache, data and Version 2 scores | Unchanged by the charts |
| Charts | Checked by the owner |

**Test period use (ML-5):** the old test dates were calculated and charted again on 2026-12-31, for
reference only. They changed no choice.

## Handoff

```text
Task:        MS-113
From -> To:  main session -> ms-reviewer
Status:      ready
Changed:     notebooks/03_Model_Improvement.ipynb, docs/PHASE2.md, docs/TASKS.md,
             docs/PROGRESS.md, aidlc-docs/02-ms113-visualizations-plan.md,
             aidlc-docs/aidlc-state.md
Evidence:    the Colab run above; python3 scripts/verify_setup.py: 11 of 11 checks passed
Not run:     separate-session review (D-018), Google Drive mode. The chart functions that need real
             results have no self-test. The main session did not inspect the charts itself
Assumptions: Phase 1 data is correct, apart from its known limits
Open risks:  ML-5 (dates already seen), TEST-1 (tests are inside the notebook, not in tests/)
Next action: review MS-111, MS-112 and MS-113 in separate read-only sessions
```
