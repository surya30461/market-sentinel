# MarketSentinel

An AI-powered stock risk analysis platform for **educational purposes**.

> **Not financial advice.** MarketSentinel explains risk concepts and estimates. It
> does not recommend buying, selling or holding any security, and it does not trade.
> Estimates can be wrong, and past behaviour does not predict future results.

**Status:** data preparation is done, and two versions of an experimental unusual-day detector
are built and in review. There is no application yet.

## What we have done so far

| Phase | What was built | Status |
| --- | --- | --- |
| 0. Setup | Project rules, eight development agents, security controls and review workflow | Done |
| 1. Data preparation | [Notebook 01](notebooks/01_data_preparation.ipynb): one year of daily prices for 20 large US stocks and SPY, cleaned, checked and normalized ([details](docs/PHASE1.md)) | Done and reviewed |
| 2. Model, Version 1 | [Notebook 02](notebooks/02_Model_Development.ipynb): Isolation Forest, volatility, Value at Risk, drawdown and an experimental Low, Moderate or High risk level ([details](docs/PHASE2.md)) | In review |
| 2. Model, Version 2 | [Notebook 03](notebooks/03_Model_Improvement.ipynb): one more feature and a hybrid of the Isolation Forest and a Z-score detector ([details](docs/PHASE2.md)) | In review |

### Version 1 and Version 2

There are no labelled real events to test against, so both versions were tested on **made-up
shocks** added to copies of the data. Each version flags about 5% of ordinary days in the
validation period.

| Made-up shocks caught, validation dates | Version 1 | Version 2 |
| --- | --- | --- |
| Average | 58.3% | 76.1% |
| Volatility | 21.7% | 77.0% |
| Volume | 69.0% | 65.0% |
| Shock types not used for tuning | 35.9% | 43.6% |

Under a rule fixed before the run, Version 2 was adopted as the experimental detector. Version 1
is kept for comparison and rollback.

**Limits:** Version 2 is slightly worse on volume, and a simple Z-score detector alone already
catches 71.5%. The validation dates had been used before, so a final test on new data is still
needed. The results say nothing about future prices, and a Low risk level does not mean safe.

### Next

- Independent reviews of notebooks 02 and 03
- A final test of Version 2 on new data, ideally at least 60 trading days
- Later phases, each with the owner's approval: see the [roadmap](docs/ROADMAP.md)

## Run the notebooks

Open each notebook in Google Colab (File, then Upload notebook) and choose Runtime, then Run
all. The free CPU runtime is enough.

1. **Notebook 01** needs a free EODHD API key. In Colab's Secrets panel, add it as
   `EODHD_API_KEY` and turn on Notebook access. Never paste the key into a cell. It gives you a
   zip of prepared data.
2. **Notebook 02** needs no key. Upload the zip from notebook 01 when asked. It gives you a zip
   of Version 1 results.
3. **Notebook 03** needs no key. Upload both zips together when asked.

**Keep EODHD data and notebook outputs private.** The source's terms prohibit
redistributing or displaying the data, so do not commit or share the CSV files or a
notebook saved with its outputs.

## What it will do

- Collect market data from free sources, with lineage and quality checks.
- Measure volatility, drawdown, beta, Value at Risk and expected shortfall.
- Forecast risk with models tested against simple baselines on later, unseen data.
- Explain each result in plain language, with its uncertainty and data age.

It will not give trade signals, price targets or personalised advice.

## What this project demonstrates

- **ML engineering:** time-ordered validation, leakage controls, baselines a model must
  beat, calibration, and model cards. These are specified in `AGENTS.md` (ML-1 to ML-10)
  and applied so far only in the experimental Phase 2 notebooks.
- **Agentic development:** eight specialist AI agents plan, build, test and review the
  project under written rules, with the owner approving every change. This part is in
  use now.

## How the agents work

These agents develop the project. They are not part of the application.

**Created.** Each agent has one short spec in `agents/`: mission, responsibilities, rules,
boundaries, handoffs and acceptance criteria. Work is divided by ownership, so data,
risk formulas, models and application code each have one responsible agent.

| Agent | Role | Can edit files |
| --- | --- | --- |
| `ms-planner` | Scope, tasks, decisions | Yes |
| `ms-data` | Market data and its quality | Yes |
| `ms-risk` | Risk formulas and wording | Yes |
| `ms-ml` | Features, models, validation | Yes |
| `ms-builder` | API, interface, tooling | Yes |
| `ms-tester` | Tests and evidence | Yes |
| `ms-reviewer` | Independent review | No (no edit tools; runs in `plan` mode) |
| `ms-security` | Security review | No (no edit tools; runs in `plan` mode) |

**Configured.** `scripts/sync_agents.py` generates the Claude Code and Codex versions from
the specs. Shared rules live once, in `AGENTS.md`. `.claude/settings.json` asks before
common commit, push and install commands, and a hook blocks common attempts to open
`.env` files. Both have [known limits](docs/WORKFLOW.md), so never keep a real key where
an agent can read it. `scripts/verify_setup.py` checks this setup. No agent framework or
extra package is used.

**Orchestrated.** The main Claude Code session follows `CLAUDE.md`:

```mermaid
flowchart LR
    O[Owner prompt] --> C[Main session picks agents]
    C -->|simple question| D[Direct answer]
    C -->|specialist question| Q[Specialists, read-only]
    C -->|change| P[One plan, owner approves]
    P --> S[Specialists, parallel when independent]
    S --> T[ms-tester]
    T --> R[ms-reviewer, and ms-security if triggered: separate sessions]
    R --> A[Owner approves commit]
```

Routing is an instruction to the model, not a guarantee. The protected
`main` branch and the owner's approval are the main controls. Test evidence, including
a mismatch, is under MS-013 in [docs/TASKS.md](docs/TASKS.md); reviews are in
`docs/reviews/`.

## Repository map

| Path | Contents |
| --- | --- |
| `AGENTS.md` | Rules shared by all coding agents |
| `CLAUDE.md` | Imports `AGENTS.md` and tells the main Claude Code session how to route work to the agents |
| `agents/` | Role specs for the eight development agents (edit these) |
| `.claude/`, `.codex/` | Native agents (generated) and tool settings |
| `docs/` | Requirements, architecture, roadmap, decisions, progress, tasks, workflow |
| `notebooks/` | The Phase 1 data preparation and Phase 2 model development notebooks |
| `tests/` | Offline tests of notebook 01, on labelled synthetic data. Notebooks 02 and 03 test themselves in Colab |
| `data/` | Local data, ignored by Git |
| `src/market_sentinel/`, `ui/`, `configs/` | Placeholders for later phases |
| `scripts/` | Agent generation and repository checks |

## Check the setup

The setup check requires Git and Python 3.11 or later, with no packages to install.

```bash
python3 scripts/verify_setup.py
```

To run the tests of notebook 01, use Python 3.13 on an Apple silicon Mac or 64-bit Intel/AMD
Linux, which the lockfile covers:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements-dev.txt
.venv/bin/pytest -q
```

To check that the tools see the agents, trust the folder when each tool asks, then:

- Claude Code: run `claude`, then `/agents`.
- Codex CLI (optional; kept for future use under D-018): run `codex`, then ask
  "Which custom agents can you spawn?"

## Work on the project

1. Pick a ready task in [docs/TASKS.md](docs/TASKS.md).
2. Follow [docs/WORKFLOW.md](docs/WORKFLOW.md): plan and approval first (WR-1 to
   WR-5 in `AGENTS.md`), then Claude Code writes and a separate read-only session
   reviews (D-018).
3. Get the owner's approval before any commit or push.

Copy `.env.example` to `.env` only when a phase needs a key. Never commit `.env`.

## Documents

[Requirements](docs/REQUIREMENTS.md) ·
[Architecture](docs/ARCHITECTURE.md) ·
[Roadmap](docs/ROADMAP.md) ·
[Decisions](docs/DECISIONS.md) ·
[Progress](docs/PROGRESS.md) ·
[Tasks](docs/TASKS.md) ·
[Workflow](docs/WORKFLOW.md)

## Licence

Not chosen yet (decision D-013). Until a licence is added, default copyright applies.
