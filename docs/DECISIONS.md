# Decisions

Only the owner moves an entry from Proposed to Accepted. To change an Accepted entry,
add a new one that supersedes it.

## Accepted

D-001 to D-006 come directly from the owner's Phase 0 request (2026-12-21). D-007,
D-014, D-017 and D-018 were accepted by the owner in the Phase 0 completion session
(2026-12-21). D-008, D-009, D-010 and D-019 were accepted by the owner on 2026-12-28
with the Phase 1 plan. D-011, D-020 and D-021 were accepted by the owner on 2026-12-29
with the Phase 2 plan. The rule behind D-022 was approved by the owner on 2026-12-29.

| ID | Decision |
| --- | --- |
| D-001 | Educational risk analysis only; financial safety rules are enforced |
| D-002 | Free resources and open-source technologies |
| D-003 | `AGENTS.md` holds shared rules and `CLAUDE.md` imports it |
| D-004 | Eight development agents, native in Claude Code and Codex where supported |
| D-005 | Claude Code and Codex CLI share development and review each other's work. **Superseded by D-018** |
| D-006 | No feature-branch commit or push without owner approval |
| D-007 | Native agents for both tools are generated from the specs in `agents/` by `scripts/sync_agents.py`; generated files are never edited by hand |
| D-008 | Language and tooling: Google Colab's default Python and pip; pandas, NumPy, Matplotlib, pytest and Ruff. No uv |
| D-009 | Storage: CSV files, with metadata in JSON. No Parquet, DuckDB or database |
| D-010 | Price source: EODHD free plan, through its end-of-day API (details below) |
| D-011 | Machine-learning stack: scikit-learn with joblib and SciPy, in Google Colab only. LightGBM and MLflow are not approved |
| D-014 | First universe: 20 large US stocks plus SPY as the broad-market benchmark ETF; daily data; one horizon of five trading days. The 20 tickers are chosen in MS-201 |
| D-017 | Phase 4 target (FR-11): defined in the table below |
| D-018 | Claude-only development with separate-session review. Supersedes D-005. Codex stays configured for future use (details below) |
| D-019 | Phase 1 is one Google Colab notebook that prepares a clean, normalized daily dataset (`docs/PHASE1.md`). Exception to the "exploration only" rule for notebooks in `docs/ARCHITECTURE.md`: in Phase 1 the notebook is the deliverable. MS-102 to MS-107 are deferred, not cancelled |
| D-020 | Phase 2 is one Google Colab notebook for model development (`docs/PHASE2.md`), under the same notebook exception as D-019. The original ingestion, risk-measure and FR-11 forecast tasks are deferred, not cancelled. Isolation Forest finds unusual days; it is not the FR-11 model |
| D-021 | Risk score, as an experimental baseline: equal weights for volatility, VaR, drawdown and average anomaly score, each ranked against the training period. Low is below 40, High is 70 or more. About 5% of validation days are flagged. A flagged latest day raises Low to Moderate |
| D-022 | Version 2 of the unusual-day detector (hybrid, `docs/PHASE2.md`) is adopted as the experimental detector, under the owner's rule fixed before the run. Version 1 is preserved for comparison and rollback. A final test on new data is still needed |

### D-017: label definition

| Item | Decision |
| --- | --- |
| Event | Label is 1 when the lowest **close** in trading days t+1 to t+5 is 5% or more below the close on day t; otherwise 0 |
| Prices | Split-adjusted closes in USD (DI-5). Dividends are not added back; this is stated wherever the target is shown |
| Threshold | Fixed: a simple return of −5% or lower |
| Time | Features use only values available at the close on day t (DI-4). The exchange trading calendar defines "trading day"; the calendar source is chosen in MS-201 |
| Overlap | One label per stock per trading day. Overlapping windows are handled by purge and an embargo of at least five trading days (ML-2) |
| Missing | A halt, delisting or gap inside the window gives "unavailable", not a 0 label (FS-5) |
| Evaluation | Per fold: Brier score, log-loss, reliability curve, PR-AUC and the positive rate (ML-6). Baselines: the historical frequency of the event, and the probability implied by an EWMA volatility estimate (ML-4) |
| Display | "Estimated probability of a close 5% or more below today's within 5 trading days: X% (range a to b). Historical rate: Y%." Always with FS-3 fields. Never as a sell, hold or "safe" call (FS-1, FS-4) |

### D-018: Claude-only workflow

- Claude Code does all development and review. Review independence comes from a
  separate top-level session in read-only (`plan`) mode, not from a second tool.
  `docs/WORKFLOW.md` describes the flow.
- AGENTS.md now reads: "The agent and session that wrote a change never approve it.
  Tool independence applies only when a second tool is in use."
- Codex configuration (`.codex/`, the generated `.codex/agents/`, `approvals.rules`)
  stays in the repository, is still generated and checked by `scripts/verify_setup.py`,
  and receives the same security rules. Codex-only Phase 0 requirements (MS-004, the
  Codex part of MS-003) are superseded.

### D-010: price source outcome

**Accepted: EODHD free plan, for daily prices only.** Official pages read 2026-12-27:
[pricing](https://eodhd.com/pricing),
[historical data](https://eodhd.com/financial-apis/api-for-historical-data-and-volumes),
[terms](https://eodhd.com/financial-apis/terms-conditions) and
[limits](https://eodhd.com/financial-apis/api-limits).

- **Plan:** past year of daily data, 20 calls a day, no card, "personal use". There are
  500 welcome calls; whether they cover calls above 20 a day is not stated.
- **Permitted:** a Non-Professional User may "store, manipulate, and analyze the data for
  private, non-commercial purposes".
- **Uncertainty accepted by the owner (2026-12-28):** the terms define a Non-Professional
  User as someone using the data "solely in a personal capacity for their own personal
  investment activities". Whether an educational project fits that is unconfirmed. The
  owner will not ask EODHD, accepts the uncertainty and will keep the data private.
- **Prohibited:** redistributing or displaying the data. Never commit it or publish
  notebook outputs that contain it (DI-7).
- **Not addressed in the terms:** educational use, cloud storage, attribution, deletion.
- **Prices:** open, high, low and close are raw. Volume is adjusted for splits;
  `adjusted_close` for splits and dividends.
- **API:** the token goes in the URL query, so request URLs must never be shown or logged
  (SEC-1). The quota resets at midnight GMT. HTTP 402 means over quota; 429 means over
  the per-minute limit.

| Other candidate | Outcome |
| --- | --- |
| yfinance | Rejected: Yahoo's terms bar automated collection without prior permission |
| Tiingo | Rejected: the free plan bars persistent storage |
| Alpha Vantage | Rejected: free daily data is limited to 100 rows; adjusted data is premium |
| Twelve Data | Rejected: free history depth unconfirmed; caching restricted |
| Massive (Polygon) | Rejected: free limits unconfirmed |
| Stooq | Not assessed |
| SEC EDGAR, FRED | Not price sources; not approved. Check their terms before any use |

A small current-stock universe has survivorship bias. ML-8 requires saying so wherever
results are shown.

## Proposed: needs the owner

| ID | Question | Recommendation | Main alternative | Needed by |
| --- | --- | --- | --- | --- |
| D-012 | API and interface | FastAPI and Streamlit | FastAPI and a React app | Phase 5 |
| D-013 | Repository licence | Apache-2.0 | MIT, or no licence | Before outside use |
| D-015 | Explanations | Fixed templates first; optional local open-weight model later | Hosted model API (may cost money) | Phase 7 |
| D-016 | Hosting | Local only for the first release | Free hosting tier | Phase 8 |
