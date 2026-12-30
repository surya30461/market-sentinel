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
