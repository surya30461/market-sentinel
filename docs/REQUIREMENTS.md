# Requirements

Status: draft for owner review. Rule IDs (FS, DI, ML, SEC, TEST, COST, WR) are defined in
`AGENTS.md`.

## Purpose and users

Help students and self-learners understand the risk of publicly traded stocks. The
user explores and learns; the platform never tells them what to trade.

## Original prediction objective

The owner's original objective (restated 2026-12-21) is to estimate, for each stock
in the universe, the **probability that its price declines by 5% or more within the
next five trading days**. This is the Phase 4 target (FR-11). The exact label
definition is decision D-017.

- It is a **risk estimate**, not a trade signal. It is shown as a calibrated
  probability with an interval and the historical base rate. It is never shown as
  "sell", "safe" or a price target (FS-1, FS-4).
- The five-day label horizon sets the ML-2 purge and embargo: at least five
  trading days.
- Baselines (ML-4) are the stock's historical frequency of such declines, and the
  probability implied by an EWMA volatility estimate.
- If the model does not beat those baselines out of sample, it is not shipped, and
  the platform shows the baseline with its limits instead (ML-4, ROADMAP Phase 4).

## Functional requirements

| ID | Requirement | Phase |
| --- | --- | --- |
| FR-1 | Ingest daily prices and corporate actions for a defined stock universe and benchmark | 2 |
| FR-2 | Validate, version and trace every dataset; quarantine bad records | 2 |
| FR-3 | Compute volatility, drawdown, beta, VaR and expected shortfall with stated conventions | 3 |
| FR-4 | Backtest VaR and show the result to the user | 3 |
| FR-5 | Forecast at least one risk quantity and compare it with baselines | 4 |
| FR-6 | Publish a model card for each released model | 4 |
| FR-7 | Serve risk results through a documented API | 5 |
| FR-8 | Show results with charts, definitions, uncertainty, as-of time and disclaimer | 6 |
| FR-9 | Explain results in plain language using only computed values | 7 |
| FR-10 | Show clear unavailable, stale and error states | 5, 6 |
| FR-11 | Estimate the probability of a decline of 5% or more within five trading days (D-017), with calibration and the base rate, compared with baselines | 4 |

## Non-functional requirements

| ID | Requirement | Rules |
| --- | --- | --- |
| NFR-1 | No advice, trade signals or execution anywhere | FS-1, FS-2 |
| NFR-2 | Results can be repeated from recorded inputs | DI-2, ML-9 |
| NFR-3 | No look-ahead in data, features or evaluation | DI-4, ML-1 to ML-3 |
| NFR-4 | Runs on one laptop, without a GPU or paid service | COST-1, COST-3 |
| NFR-5 | No credentials in the repository or logs | SEC-1 |
| NFR-6 | Default test run is deterministic and offline | TEST-2 |
| NFR-7 | Interface is keyboard usable and does not rely on colour alone | |
| NFR-8 | Dependency licences and data terms are recorded | COST-2 |

## Out of scope

Trading, brokerage links, portfolio management for others, personalised advice,
price targets, intraday or real-time data, options and other derivatives, user
accounts, and storing personal data.

## Assumptions to confirm

- Daily data is enough for the educational goal.
- The first release runs locally for one user.
- Confirmed by D-014 (2026-12-21): 20 large US stocks plus SPY as benchmark, daily data,
  five-trading-day horizon.
