---
name: journal
description: Append structured decision lines to the trading journal and compute performance metrics. Use after every decision, including rejections, and for the end-of-day report.
---

# Journal

Every decision gets one line, including the ones rejected. Judges ask what failed and why, and this file answers it.

## Log a decision

```bash
python scripts/journal.py log --state-dir $STATE_DIR --agent <your role> \
  --action <ACTION> --symbol US.NVDA --leg orb --reason "<one sentence>" --data '<json>'
```

Actions: `SCOUT`, `PROPOSE`, `SKIP`, `APPROVE`, `REJECT`, `ENTER`, `EXIT`, `CANCEL`, `HALT`, `KILL_SWITCH`, `NOTE`.

`journal.py` appends to the file locally, and a local write is session-local. After every log, persist the file: read `$STATE_DIR/journal/<date>/<agent>.jsonl` and Write its full content back to that same path with the Write tool. Only the Write tool keeps the line for later sessions and the Reporter.

Each agent writes only its own file, `$STATE_DIR/journal/<date>/<agent>.jsonl`. Never edit another agent's file or an earlier line.

## Equity curve

```bash
python scripts/journal.py equity --state-dir $STATE_DIR
```

Sets one `date,equity` row per session in `$STATE_DIR/equity.csv`, taken from the Watchdog's last journal line that carries `total_asset`. It fills earlier missing days and is safe to re-run. It prints `missing`, the dates whose Watchdog journal has no `total_asset`. Persist `equity.csv` with the Write tool afterwards.

## Metrics

```bash
python scripts/journal.py metrics --state-dir $STATE_DIR --out report.json
```

Reads `$STATE_DIR/equity.csv` (`date,equity`, one row per session close) and every journal file. Returns daily and cumulative return, annualised Sharpe, maximum drawdown, hit rate, expectancy, profit factor, results per leg, and decision counts.

## Where state lives

`$STATE_DIR` is a Qoder Memory Store. A file is visible to later sessions only if it was written with the Write tool; a Bash or script write is session-local and is lost when the session ends. After a script writes or appends a state file, read it and Write its full content back to the same path. There is nothing to commit or push. Each agent writes only its own files, and each file must stay under 100 KB.
