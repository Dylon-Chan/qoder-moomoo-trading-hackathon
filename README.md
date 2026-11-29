# Moomoo x Qoder paper-trading agents

Seven Qoder Cloud Agents that trade a simulated US account for the Moomoo x Qoder AI Trading Agent Challenge. One coordinator runs a four-step pipeline. A separate watchdog enforces stops and the kill switch. A reporter writes the daily result.

All trading is simulated. Do not point these agents at a live account.

## Challenge submission

| | |
|---|---|
| Deck | [seven-agents-deck-qhne6v33q1i.qoder.website](https://seven-agents-deck-qhne6v33q1i.qoder.website), source in [`submission/deck/`](submission/deck/) |
| Demo video | [`submission/demo/dashboard-demo.mp4`](submission/demo/dashboard-demo.mp4), 2:32, the dashboard narrated |
| Result | $95,221.63 at the 27 Nov close, −4.78% from $100,000. Max drawdown 7.2% on closes. The 10% kill switch never fired |
| Every number, with its source | [`submission/facts.md`](submission/facts.md) |
| Decision log | [`submission/evidence/decisions.csv`](submission/evidence/decisions.csv), 4,706 lines, rejections included |
| Trades and fills | [`submission/evidence/trades.csv`](submission/evidence/trades.csv), P&L computed from fill prices |
| Agent state | [`submission/evidence/memory-store/`](submission/evidence/memory-store/), the Qoder Memory Store as of 28 Nov |
| What worked and what failed | Slides 12 and 13 of the deck. The largest loss came from the Qoder account running out of credits on 20 Nov, which skipped the 15:50 flatten. Two shorts stayed open, and NVIDIA reinstated Jensen Huang before Monday's open |
| Dashboard | [trading-hackathon-dashboard](https://github.com/Dylon-Chan/trading-hackathon-dashboard), read-only, built with Qoder |

![Architecture: schedules trigger an orchestrator with four child agents, plus a watchdog and a reporter, all reaching the Moomoo MCP](docs/architecture.png)

## How it works

| Agent | Triggered by | Does | Moomoo access |
|---|---|---|---|
| [Orchestrator](agents/orchestrator) | Cron, 10 schedules | Runs the four steps in order, passes file paths | None |
| [Analyst](agents/analyst) | Orchestrator | Scouts stocks in play, writes the watchlist | Quotes and news |
| [Strategist](agents/strategist) | Orchestrator | Runs the entry rules, writes proposals | Price bars |
| [Risk Manager](agents/risk-manager) | Orchestrator | Runs the risk gate, writes approved tickets | Account, read-only |
| [Executor](agents/executor) | Orchestrator | Re-runs the risk gate, places approved tickets | Paper orders |
| [Watchdog](agents/watchdog) | Cron, 3 active schedules on a 5-minute grid, never two at once | Stops, daily loss cap, kill switch, end-of-day flatten | Cancel and close |
| [Reporter](agents/reporter) | Cron, 16:20 ET | Daily report and metrics | None |

Every decision an agent makes about a trade comes from a script, not from the model. The model gathers inputs, runs the script and records the result.

Everything the agents need at run time lives in Qoder Cloud. The rule scripts and their config travel inside the skills. Watchlists, tickets, the decision journal and reports go to a Qoder Memory Store. No GitHub repo is mounted.

- [Architecture](docs/architecture.md) and the [diagram](docs/architecture.drawio)
- [Strategy](docs/strategy.md): what is traded, the if-then rules, and the evidence
- [Risk controls](docs/risk-controls.md): every limit and where it is enforced
- [State](docs/state.md): what the agents store and where
- [Setup](docs/setup.md): creating the agents on Qoder
- [Open questions](docs/open-questions.md): what the live run settled and what is still open

## Layout

```
agents/<name>/     system-prompt.md, generated template.json and README.md
skills/<name>/     SKILL.md and the scripts that hold the rules
config/            agents, limits, strategy, calendar, Moomoo tool catalogue (bundled into skills on deploy)
schedules/         cron schedules
scripts/           build_templates.py, deploy.py, check_drawio.py
tests/             behaviour tests for the rule scripts
docs/              design documents and the diagram
```

## Commands

Python 3.12, standard library only.

```bash
uv run --no-project --python 3.12 python -m unittest discover -s tests
```

```bash
uv run --no-project --python 3.12 python scripts/build_templates.py
```

```bash
uv run --no-project --python 3.12 python scripts/deploy.py apply --dry-run
```

```bash
uv run --no-project --python 3.12 python scripts/check_drawio.py docs/architecture.drawio
```

```bash
uv run --no-project --python 3.12 python scripts/render_drawio.py docs/architecture.drawio docs/architecture.png
```

## Status

The agents traded the competition paper account from 17 to 27 Nov 2026: 900 scheduled runs, 24 entries, 22 closed trades. Scheduled runs stopped from 13:20 ET on 25 Nov, when the Qoder account ran out of credits. The rule scripts and schedule timing are covered by `tests/`. What the live run settled is in [open questions](docs/open-questions.md).
