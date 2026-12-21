# Decisions

Only the owner moves an entry from Proposed to Accepted. To change an Accepted entry,
add a new one that supersedes it.

## Accepted

D-001 to D-006 come directly from the owner's Phase 0 request (2026-12-21). D-007,
D-014, D-017 and D-018 were accepted by the owner in the Phase 0 completion session
(2026-12-21).

| ID | Decision |
| --- | --- |
| D-001 | Educational risk analysis only; financial safety rules are enforced |
| D-002 | Free resources and open-source technologies |
| D-003 | `AGENTS.md` holds shared rules and `CLAUDE.md` imports it |
| D-004 | Eight development agents, native in Claude Code and Codex where supported |
| D-005 | Claude Code and Codex CLI share development and review each other's work. **Superseded by D-018** |
| D-006 | No feature-branch commit or push without owner approval |
| D-007 | Native agents for both tools are generated from the specs in `agents/` by `scripts/sync_agents.py`; generated files are never edited by hand |
| D-014 | First universe: 20 large US stocks plus SPY as the broad-market benchmark ETF; daily data; one horizon of five trading days. The 20 tickers are chosen in MS-201 |
| D-017 | Phase 4 target (FR-11): defined in the table below |
| D-018 | Claude-only development with separate-session review. Supersedes D-005. Codex stays configured for future use (details below) |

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

## Proposed: needs the owner

| ID | Question | Recommendation | Main alternative | Needed by |
| --- | --- | --- | --- | --- |
| D-008 | Language and tooling | Python 3.12, uv, Ruff, mypy, pytest | pip and venv | Phase 1 |
| D-009 | Storage | Parquet files queried with DuckDB | SQLite or PostgreSQL | Phase 1 |
| D-010 | Data sources | Assess before choosing; see below | | Phase 2 |
| D-011 | Machine-learning stack | scikit-learn first; LightGBM only if evidence supports it; MLflow run locally | Plain run files | Phase 4 |
| D-012 | API and interface | FastAPI and Streamlit | FastAPI and a React app | Phase 5 |
| D-013 | Repository licence | Apache-2.0 | MIT, or no licence | Before outside use |
| D-015 | Explanations | Fixed templates first; optional local open-weight model later | Hosted model API (may cost money) | Phase 7 |
| D-016 | Hosting | Local only for the first release | Free hosting tier | Phase 8 |

### D-010: candidate sources

None is approved. Current terms, limits and redistribution rights are **unverified**;
MS-201 must check them at the source.

| Candidate | Possible use | Question to settle |
| --- | --- | --- |
| SEC EDGAR | Filings and company facts | Fair-access rules and required contact header |
| FRED | Interest rates and macro series | Per-series copyright and API terms |
| Alpha Vantage | Daily prices | Whether the free limit covers the universe |
| Stooq | Daily price files | Automated-use and redistribution terms |
| yfinance | Daily prices | Unofficial access; whether Yahoo's terms allow this use |

A small current-stock universe has survivorship bias. ML-8 requires saying so wherever
results are shown.
