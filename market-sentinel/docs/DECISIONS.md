# Decisions

Only the owner moves an entry from Proposed to Accepted. To change an Accepted entry,
add a new one that supersedes it.

## Accepted

These come directly from the owner's Phase 0 request (2026-12-21).

| ID | Decision |
| --- | --- |
| D-001 | Educational risk analysis only; financial safety rules are enforced |
| D-002 | Free resources and open-source technologies |
| D-003 | `AGENTS.md` holds shared rules and `CLAUDE.md` imports it |
| D-004 | Eight development agents, native in Claude Code and Codex where supported |
| D-005 | Claude Code and Codex CLI share development and review each other's work |
| D-006 | No feature-branch commit or push without owner approval |

## Proposed: needs the owner

| ID | Question | Recommendation | Main alternative | Needed by |
| --- | --- | --- | --- | --- |
| D-007 | How are native agents kept in step? | Generate both formats from `agents/` | Maintain 16 files by hand | Phase 0 |
| D-008 | Language and tooling | Python 3.12, uv, Ruff, mypy, pytest | pip and venv | Phase 1 |
| D-009 | Storage | Parquet files queried with DuckDB | SQLite or PostgreSQL | Phase 1 |
| D-010 | Data sources | Assess before choosing; see below | | Phase 2 |
| D-011 | Machine-learning stack | scikit-learn first; LightGBM only if evidence supports it; MLflow run locally | Plain run files | Phase 4 |
| D-012 | API and interface | FastAPI and Streamlit | FastAPI and a React app | Phase 5 |
| D-013 | Repository licence | Apache-2.0 | MIT, or no licence | Before outside use |
| D-014 | First universe and horizon | About 20 large US stocks and one broad-market ETF; daily data; 1-day and 10-day horizons | Wider universe | Phase 2 |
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
