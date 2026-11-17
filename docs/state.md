# State

Every scheduled run is a fresh session, so the agents keep their state in one Qoder Memory Store, `trader-state`. It is mounted read-write on all seven templates and appears inside each session at `/data/.qoder/awareness/trader/`, which the agents know as `$STATE_DIR`.

Nothing is stored outside Qoder. Code and limits are not in the store. They travel inside the skills, pinned to an uploaded version.

| Path under `$STATE_DIR` | Writer | Contents |
|---|---|---|
| `kill_switch.json` | Watchdog sets it. Only you clear it. | `{"active", "reason", "set_at", "set_by"}` |
| `day/<date>.json` | Watchdog, first run of the day | `{"day_start_equity"}` |
| `watchlist/<date>.json` | Analyst | Up to 10 candidates: symbol, pre-market move, dollar volume, market cap. Numbers only |
| `watchlist/<date>.notes.json` | Analyst | Catalyst and headlines per symbol. Untrusted text, read only by the Reporter |
| `cycles/<cycle_id>/signals.json` | Strategist | Proposals and skips from `signal_rules.py` |
| `cycles/<cycle_id>/tickets.json` | Risk Manager | Approved tickets and rejections from `risk_check.py` |
| `cycles/<cycle_id>/verify.json` | Executor | The Executor's own run of the risk gate |
| `plan/<date>.json` | Executor | Stop price per symbol, written before the order is sent |
| `journal/<date>/<agent>.jsonl` | Each agent, its own file | One line per decision, including rejections |
| `equity.csv` | Reporter | `date,equity`, one row per session close |
| `reports/<date>.md` and `.json` | Reporter | End-of-day report and metrics |

Each file has one writer and stays under the store's 100 KB limit per entry.

## Kill switch

```bash
uv run --no-project --python 3.12 python scripts/deploy.py kill-switch on --reason "manual stop"
```

```bash
uv run --no-project --python 3.12 python scripts/deploy.py kill-switch off
```

When it is on, the Orchestrator and Executor stop at their next check. The Watchdog keeps closing positions that hit a stop. No agent is told to clear it.

## Getting the journal out

The submission needs the decision log and results. Download everything in the store:

```bash
uv run --no-project --python 3.12 python scripts/deploy.py export --out export
```
