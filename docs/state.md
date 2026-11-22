# State

Every scheduled run is a fresh session, so the agents keep their state in one Qoder Memory Store, `trader-state`. It is mounted read-write on all seven templates and appears inside each session at `/data/.qoder/awareness/trader/`, which the agents know as `$STATE_DIR`.

Nothing is stored outside Qoder. Code and limits are not in the store. They travel inside the skills, pinned to an uploaded version.

| Path under `$STATE_DIR` | Writer | Contents |
|---|---|---|
| `kill_switch.json` | Watchdog sets it. Only you clear it. | `{"active", "reason", "set_at", "set_by"}` |
| `day/<date>.json` | Watchdog, first run of the day | `{"day_start_equity"}` |
| `watchlist/<date>.json` | Analyst. If the scout failed twice, the Orchestrator writes an exact copy of the most recent earlier watchlist | Up to 20 candidates: symbol, pre-market move, dollar volume, market cap. Numbers only |
| `watchlist/<date>.notes.json` | Analyst | Catalyst and headlines per symbol. Untrusted text, read only by the Reporter |
| `watchlist/<date>.universe.json` | Analyst | The scout's 400 screened symbols with market cap, previous close and 5-day average turnover. Numbers only |
| `watchlist/<date>.open.json` | Strategist, once a day: the first entry cycle before 10:30 that has no proposals | Up to six names added at the open, with their score and method. Once it exists the day's list is locked |
| `cycles/<cycle_id>/signals.json` | Strategist | Proposals and skips from `signal_rules.py`. Saved only for a cycle with a proposal; every skip and its evidence is also in the journal |
| `plan/<date>.json` | Executor | Stop price per symbol, written before the order is sent. The stop also rides in the order's `text` as a fallback |
| `journal/<date>/<agent>.<HHMM>.jsonl` | Each agent, one file per run | One line per decision, including rejections. Files from before 18 Nov 11:30 ET have no `<HHMM>` part |
| `cycles/<date>.static/<symbol>.json` | Strategist | Daily bars and opening-volume history for one symbol, stored by the 09:30 prepare run; the opening bar is added by the first entry cycle. `"no_history": true` marks a symbol whose history came back empty, so it is not fetched again. One file per symbol, so adding a symbol saves about 2 KB |
| `equity.csv` | Reporter | `date,equity`, one row per session close |
| `reports/<date>.md` and `.json` | Reporter | End-of-day report and metrics |

Each file has one writer and stays under the store's 100 KB limit per entry.

## How writes persist

Only the Write tool persists a file to the store. A file written by Bash or by a script is session-local: other agents in the same session can read it (children of one coordinator share a filesystem), but it is lost when the session ends. So after a script writes or appends a state file, the agent reads it and writes its full content back to the same `$STATE_DIR` path with the Write tool. The journal, watchlist, equity curve, plan and reports all cross sessions this way.

Within one trading cycle the hand-offs (`signals.json`, `tickets.json`, `verify.json`) stay in the coordinator's shared filesystem and need no persistence. Each cycle has a save folder, `/tmp/trader/<cycle_id>/save`, that mirrors `$STATE_DIR`. The Strategist, Risk Manager and Executor write hand-offs, journal lines and new cache files there with Bash and report at once. After the Executor, the Orchestrator copies a fixed list into the store with the Write tool: the journal, the watchlist, the static cache, and `signals.json` when the cycle has a proposal. `tickets.json` and `verify.json` stay in the session; their decisions are in the journal. A time guard stops the save 10 minutes into the cycle, keeping only the journal, so a cycle ends before its 13-minute cut-off instead of running on unattended. Retyping a file through Write takes a minute or more, so no order waits for it. The one exception is the stop plan, which the Executor writes before the order. Across sessions — scout to entries, executor to watchdog, journal to reporter, equity to the next day — the Write tool carries the file forward. The Watchdog also recovers stops from entry orders' `text` (see [architecture](architecture.md)), so a stop reaches it even if the plan file did not persist.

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
