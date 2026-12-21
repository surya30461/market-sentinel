# MarketSentinel

An AI-powered stock risk analysis platform for **educational purposes**.

> **Not financial advice.** MarketSentinel explains risk concepts and estimates. It
> does not recommend buying, selling or holding any security, and it does not trade.
> Estimates can be wrong, and past behaviour does not predict future results.

**Status: Phase 0, project setup.** There is no application to run yet.

## What it will do

- Collect market data from free sources, with lineage and quality checks.
- Measure volatility, drawdown, beta, Value at Risk and expected shortfall.
- Forecast risk with models tested against simple baselines on later, unseen data.
- Explain each result in plain language, with its uncertainty and data age.

It will not give trade signals, price targets or personalised advice.

## Repository map

| Path | Contents |
| --- | --- |
| `AGENTS.md` | Rules shared by all coding agents |
| `CLAUDE.md` | Imports `AGENTS.md` for Claude Code |
| `agents/` | Role specs for the eight development agents (edit these) |
| `.claude/`, `.codex/` | Native agents (generated) and tool settings |
| `docs/` | Requirements, architecture, roadmap, decisions, progress, tasks, workflow |
| `src/market_sentinel/` | Application packages, empty until Phase 1 |
| `ui/`, `tests/`, `configs/`, `data/`, `notebooks/` | Placeholders for later phases |
| `scripts/` | Agent generation and repository checks |

## Check the setup

Requires Git and Python 3.11 or later. No packages to install.

```bash
python3 scripts/verify_setup.py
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
