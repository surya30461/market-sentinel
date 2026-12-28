# Architecture

Status: proposed. Nothing here is implemented. Technology names depend on decisions
still marked Proposed in `docs/DECISIONS.md`.

## Data flow

```mermaid
flowchart LR
    S[Free data sources] --> I[Ingest and validate]
    I -->|fails| Q[Quarantine]
    I --> R[(Versioned raw data)]
    R --> P[Point-in-time datasets]
    P --> K[Risk measures]
    P --> F[Features]
    F --> M[Models]
    M --> K
    K --> A[API]
    A --> U[Interface]
    K --> E[Explanations]
    E --> A
```

## Layers

| Layer | Path | Owner | May import |
| --- | --- | --- | --- |
| Common | `src/market_sentinel/common/` | `ms-builder` | nothing internal |
| Data | `src/market_sentinel/data/` | `ms-data` | common |
| Features | `src/market_sentinel/features/` | `ms-ml` | common, data |
| Models | `src/market_sentinel/models/` | `ms-ml` | common, features |
| Risk | `src/market_sentinel/risk/` | `ms-risk` | common, data, models |
| API and explanations | `src/market_sentinel/api/` | `ms-builder` | common, risk |
| Interface | `ui/` | `ms-builder` | API over HTTP only |

Imports go one way. The risk layer is the only source of numbers for the API,
interface and explanations. Target definitions are written in documentation agreed by
`ms-risk` and `ms-ml`, so models never import the risk layer.

## Contracts

To be turned into typed schemas in Phase 1.

**Dataset metadata:** source, terms reference, retrieved-at (UTC), schema version,
content hash, price adjustment, currency, exchange calendar, synthetic flag.

**Observation:** instrument ID, event time, available-at time, field, value.

**Risk result:** instrument, measure, value and unit, status (`ok`, `stale`,
`unavailable`), reason, as-of time, method, window, horizon, confidence level,
uncertainty, dataset hash, model version (if any), disclaimer.

A result with status `unavailable` has no value. Callers must handle it.

## Trust boundaries

| Boundary | Main risk | Control |
| --- | --- | --- |
| Source to ingestion | Malformed or hostile content | Schema checks, size limits, timeouts, SEC-3 |
| User to API | Bad or excessive input | Typed validation, allowlists, limits |
| Text to language model | Prompt injection, invented numbers | Structured input, number check, FS-6 |
| Agent to repository | Unapproved or unsafe change | Approval gates, WR-1 to WR-5, separate-session review, protected `main` |

## Folder structure

```text
market-sentinel/
├── AGENTS.md  CLAUDE.md  README.md  .gitignore  .env.example
├── agents/                 role specs (source)
├── .claude/                settings and generated agents
├── .codex/                 config, command rules and generated agents
├── docs/                   project documents, reviews/
├── scripts/                agent generation and setup checks
├── src/market_sentinel/    common, data, features, models, risk, api
├── ui/                     interface
├── tests/                  unit, integration, data_quality, ml_validation, fixtures
├── configs/                non-secret configuration
├── data/                   local data, ignored by Git
└── notebooks/              exploration only, never imported (Phase 1 exception below)
```

**Phase 1 exception (D-019):** `notebooks/01_data_preparation.ipynb` is the Phase 1
deliverable. It is still never imported. See `docs/PHASE1.md`.
