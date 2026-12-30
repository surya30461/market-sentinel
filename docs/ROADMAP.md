# Roadmap

Phases run in order. The owner approves each exit gate before the next phase starts.
No dates are set. Tasks are in `docs/TASKS.md`.

| Phase | Goal | Exit gate |
| --- | --- | --- |
| 0. Setup | Rules, agents, documents, workflow | `scripts/verify_setup.py` passes; Claude Code lists all eight agents (Codex not required, D-018); separate-session review has no open blocker or major finding; `main` protected; owner approves |
| 1. Data preparation (revised, D-019) | One Colab notebook that produces a clean, normalized daily dataset | `docs/PHASE1.md` acceptance criteria met, including a real-data Run All in Colab; reviews have no open blocker or major finding; owner approves |
| 2. Model development (revised, D-020) | One Colab notebook: anomaly detection and an experimental risk score | `docs/PHASE2.md` run recorded; separate-session reviews have no open blocker or major finding; owner approves |
| Data (original Phase 2, deferred) | Approved source, ingestion, validation, storage | Every dataset has DI-2 metadata; quarantine and as-of tests pass |
| 3. Risk measures | Volatility, drawdown, beta, VaR, expected shortfall | Values match independent calculations; VaR backtest reported |
| 4. Machine learning | Baselines, a validated forecast of the probability of a 5% or greater decline within five trading days (FR-11, D-017), model card | Beats baselines out of sample, or is documented as rejected; leakage tests pass |
| 5. API | Risk results over HTTP | Contract, error and limit tests pass; security review done |
| 6. Interface | Educational dashboard | FS-3 shown on every result; accessibility check done |
| 7. Explanations | Plain-language text from computed values | Every number in the text traces to a result; advice-wording tests pass |
| 8. Release | Hardening, documentation, first release | Full security and rule audit; clean-machine setup test |

**Phase 1 scope (approved 2026-12-28):** the original foundation work (packaging, CI,
scanning, typed contracts, configuration, import checks: MS-102 to MS-107) is deferred,
not cancelled. The owner has not yet set when it runs; later tasks still depend on it.
Feature engineering, model training and the dashboard are not part of Phase 1.

**Phase 2 scope (approved 2026-12-29):** the original data phase is deferred, not cancelled.
Phases 3 and 4 keep their goals; the Phase 2 notebook covers only a small part of them.

Phase 4 may end with the model rejected. The platform still works on Phase 3 measures.
