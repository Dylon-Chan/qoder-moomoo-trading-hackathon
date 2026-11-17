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

Each agent writes only its own file, `$STATE_DIR/journal/<date>/<agent>.jsonl`. Never edit another agent's file or an earlier line.

## Metrics

```bash
python scripts/journal.py metrics --state-dir $STATE_DIR --out report.json
```

Reads `$STATE_DIR/equity.csv` (`date,equity`, one row per session close) and every journal file. Returns daily and cumulative return, annualised Sharpe, maximum drawdown, hit rate, expectancy, profit factor, results per leg, and decision counts.

## Saving state

State lives in its own repo at `$STATE_DIR`. After your work:

```bash
cd $STATE_DIR && git add -A && git commit -m "state: <role> <cycle>" && git pull --rebase && git push
```

If the push is rejected, pull with rebase and push again. Each agent writes only its own files, so a rebase never conflicts.
