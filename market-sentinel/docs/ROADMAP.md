# Roadmap

Phases run in order. The owner approves each exit gate before the next phase starts.
No dates are set. Tasks are in `docs/TASKS.md`.

| Phase | Goal | Exit gate |
| --- | --- | --- |
| 0. Setup | Rules, agents, documents, workflow | `scripts/verify_setup.py` passes; both tools list all eight agents; owner approves the setup branch |
| 1. Foundation | Packaging, checks, CI, typed contracts | Clean checkout installs and passes lint, types and tests with documented commands |
| 2. Data | Approved source, ingestion, validation, storage | Every dataset has DI-2 metadata; quarantine and as-of tests pass |
| 3. Risk measures | Volatility, drawdown, beta, VaR, expected shortfall | Values match independent calculations; VaR backtest reported |
| 4. Machine learning | Baselines, a validated risk forecast, model card | Beats baselines out of sample, or is documented as rejected; leakage tests pass |
| 5. API | Risk results over HTTP | Contract, error and limit tests pass; security review done |
| 6. Interface | Educational dashboard | FS-3 shown on every result; accessibility check done |
| 7. Explanations | Plain-language text from computed values | Every number in the text traces to a result; advice-wording tests pass |
| 8. Release | Hardening, documentation, first release | Full security and rule audit; clean-machine setup test |

Phase 4 may end with the model rejected. The platform still works on Phase 3 measures.
