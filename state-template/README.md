# State repo template

The agents write their state to a second, private repo. Copy this folder's contents into that repo's root to start it.

Code, config and skills live in the main repo, which the agents mount read-only. An agent that is manipulated through something it read can then change state files, but not the rules, the limits or the account pin.

| Path | Writer | Contents |
|---|---|---|
| `kill_switch.json` | Watchdog sets it. Only you clear it. | `{"active", "reason", "set_at", "set_by"}` |
| `day/<date>.json` | Watchdog, first run of the day | `{"day_start_equity"}` |
| `watchlist/<date>.json` | Analyst | Up to 10 candidates with pre-market move, dollar volume and catalyst |
| `cycles/<cycle_id>/signals.json` | Strategist | Proposals and skips from `signal_rules.py` |
| `cycles/<cycle_id>/tickets.json` | Risk Manager | Approved tickets and rejections from `risk_check.py` |
| `cycles/<cycle_id>/verify.json` | Executor | The Executor's own run of the risk gate |
| `plan/<date>.json` | Executor | Stop price per symbol, published before the order is sent |
| `journal/<date>/<agent>.jsonl` | Each agent, its own file | One line per decision, including rejections |
| `equity.csv` | Reporter | `date,equity`, one row per session close |
| `reports/<date>.md` and `.json` | Reporter | End-of-day report and metrics |

Each file has one writer, so two sessions pushing at once never conflict.

## Kill switch

To stop new trades, set `"active": true` in `kill_switch.json` and push. The Orchestrator and Executor stop at their next check. The Watchdog keeps closing positions that hit a stop.

To resume, set `"active": false` and push. No agent is told to clear it.
