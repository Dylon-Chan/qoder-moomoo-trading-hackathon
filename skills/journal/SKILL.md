---
name: journal
description: Append structured decision lines to the trading journal and compute performance metrics. Use after every decision, including rejections, and for the end-of-day report.
---

# Journal

Every decision gets one line, including the ones rejected. Judges ask what failed and why, and this file answers it.

## Log a decision

```bash
python scripts/journal.py log --state-dir $STATE_DIR --agent <your role> \
  --action <ACTION> --symbol US.NVDA --leg orb --reason "<one sentence>" --data '<json>' --part <HHMM>
```

`--part` names this run's own file. Choose it once at the start of the run, as the run's start time in Eastern `HHMM` (the cycle id's time for a trading cycle, for example `1115`), and pass the same value to every log call in the run.

Actions: `SCOUT`, `PROPOSE`, `SKIP`, `APPROVE`, `REJECT`, `ENTER`, `EXIT`, `CANCEL`, `HALT`, `KILL_SWITCH`, `NOTE`.

`journal.py` appends to `$STATE_DIR/journal/<date>/<agent>.<part>.jsonl` locally, and a local write is session-local. Log every line of the run first, in as few Bash commands as you can. Then persist once, as the last step of the run: read that one file and Write its full content back to the same path with the Write tool. The file holds only this run's lines, so the write is small. Only the Write tool keeps the lines for later sessions and the Reporter.

**Inside a trading cycle** (Strategist, Risk Manager), pass `--state-dir $SAVE` instead and do not persist anything: the lines land in `$SAVE/journal/...`, and the Orchestrator saves the whole save folder after the order. The Orchestrator does the same in `prepare`, `entries` and `spy_close` cycles. The steps above are for the other runs: the Executor (its `ENTER` lines are saved by itself, right after its orders), Analyst, Watchdog, Reporter, and the Orchestrator's `scout` cycle.

Never read, rewrite or repair a journal file from an earlier run, yours or another agent's. Earlier files are already persisted.

## Read a day

```bash
python scripts/journal.py show --state-dir $STATE_DIR --date <date>
```

Prints every decision of the day in time order from all files. Routine Watchdog notes are left out; add `--all` to include them.

## Equity curve

```bash
python scripts/journal.py equity --state-dir $STATE_DIR
```

Sets one `date,equity` row per session in `$STATE_DIR/equity.csv`, taken from the Watchdog's last journal line that carries `total_asset`. It fills earlier missing days and is safe to re-run. It prints `missing`, the dates whose Watchdog journal has no `total_asset`. Persist `equity.csv` with the Write tool afterwards.

## Metrics

```bash
python scripts/journal.py metrics --state-dir $STATE_DIR --out report.json
```

Reads `$STATE_DIR/equity.csv` (`date,equity`, one row per session close) and every journal file. Returns daily and cumulative return, annualised Sharpe, maximum drawdown, hit rate, expectancy, profit factor, results per leg, and decision counts. A closing order logged twice (two `EXIT` lines with the same `order_id`) counts as one trade.

## Where state lives

`$STATE_DIR` is a Qoder Memory Store. A file is visible to later sessions only if it was written with the Write tool; a Bash or script write is session-local and is lost when the session ends. After a script writes or appends a state file, read it and Write its full content back to the same path. There is nothing to commit or push. Each agent writes only its own files, and each file must stay under 100 KB.
