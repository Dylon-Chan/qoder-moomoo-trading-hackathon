"""Append one decision to the journal, or summarise performance.

    python journal.py log --state-dir $STATE_DIR --agent executor --action ENTER \
        --symbol US.NVDA --leg orb --reason "ticket approved" --data '{"qty": 100, "fill": 146.3}'
    python journal.py equity --state-dir $STATE_DIR
    python journal.py metrics --state-dir $STATE_DIR --out report.json

Each agent appends to its own file, <state-dir>/journal/<date>/<agent>.jsonl, so
concurrent sessions never edit the same file. The equity curve is
<state-dir>/equity.csv with rows "date,equity" for each session's close.
Closed trades are journal lines with action EXIT and data {"pnl": ..., "risk_usd": ...}.
"""
import argparse
import csv
import datetime
import json
import math
import pathlib
import statistics
import zoneinfo

ACTIONS = ["SCOUT", "PROPOSE", "SKIP", "APPROVE", "REJECT", "ENTER", "EXIT", "CANCEL", "HALT", "KILL_SWITCH", "NOTE"]
NEW_YORK = zoneinfo.ZoneInfo("America/New_York")
START_EQUITY = 100_000.0
WATCHDOG = "watchdog"


def log(args):
    now = datetime.datetime.now(NEW_YORK)
    line = {
        "ts_et": now.isoformat(timespec="seconds"),
        "agent": args.agent,
        "action": args.action,
        "symbol": args.symbol,
        "leg": args.leg,
        "reason": args.reason,
        "data": json.loads(args.data),
    }
    path = pathlib.Path(args.state_dir) / "journal" / str(now.date()) / f"{args.agent}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(json.dumps(line) + "\n")
    print(f"logged {args.action} to {path}")


def read_equity(state_dir):
    path = pathlib.Path(state_dir) / "equity.csv"
    if not path.exists():
        return []
    with path.open() as handle:
        return [(row["date"], float(row["equity"])) for row in csv.DictReader(handle)]


def closing_equity(lines):
    """total_asset from the Watchdog's latest journal line that carries one, or None."""
    closing = None
    for line in sorted(lines, key=lambda line: str(line.get("ts_et"))):
        data = line.get("data")
        if str(line.get("agent", "")).endswith(WATCHDOG) and isinstance(data, dict) \
                and isinstance(data.get("total_asset"), (int, float)):
            closing = float(data["total_asset"])
    return closing


def parse_lines(text):
    """Journal lines that parse as JSON objects. A damaged line is skipped, not fatal."""
    lines = []
    for row in text.splitlines():
        try:
            line = json.loads(row)
        except json.JSONDecodeError:
            continue
        if isinstance(line, dict):
            lines.append(line)
    return lines


def equity(args):
    """Set one equity.csv row per session from the Watchdog journals. Safe to re-run; fills earlier missing days."""
    state_dir = pathlib.Path(args.state_dir)
    rows = dict(read_equity(state_dir))
    by_date = {}
    for path in sorted((state_dir / "journal").glob(f"*/*{WATCHDOG}.jsonl")):
        by_date.setdefault(path.parent.name, []).extend(parse_lines(path.read_text()))
    missing = []
    for date, lines in by_date.items():
        closing = closing_equity(lines)
        if closing is None:
            missing.append(date)
        else:
            rows[date] = closing
    text = "\n".join(["date,equity"] + [f"{date},{rows[date]}" for date in sorted(rows)]) + "\n"
    (state_dir / "equity.csv").write_text(text)
    print(json.dumps({"equity_csv": str(state_dir / "equity.csv"), "rows": len(rows), "missing": missing}))


def read_journal(state_dir):
    lines = []
    for path in sorted((pathlib.Path(state_dir) / "journal").glob("*/*.jsonl")):
        lines += [json.loads(text) for text in path.read_text().splitlines() if text.strip()]
    return sorted(lines, key=lambda line: line["ts_et"])


def summarise(equity, journal):
    values = [START_EQUITY] + [value for _, value in equity]
    returns = [later / earlier - 1 for earlier, later in zip(values, values[1:])]
    peak, max_drawdown = values[0], 0.0
    for value in values:
        peak = max(peak, value)
        max_drawdown = max(max_drawdown, 1 - value / peak)
    report = {
        "sessions": len(returns),
        "cumulative_return": values[-1] / START_EQUITY - 1,
        "daily_returns": dict(zip([date for date, _ in equity], returns)),
        "max_drawdown": max_drawdown,
        "sharpe_annualised": None,
    }
    if len(returns) >= 2 and statistics.stdev(returns) > 0:
        report["sharpe_annualised"] = statistics.mean(returns) / statistics.stdev(returns) * math.sqrt(252)

    exits = [line for line in journal if line["action"] == "EXIT" and "pnl" in line["data"]]
    wins = [line["data"]["pnl"] for line in exits if line["data"]["pnl"] > 0]
    losses = [line["data"]["pnl"] for line in exits if line["data"]["pnl"] <= 0]
    report["trades"] = {
        "closed": len(exits),
        "hit_rate": len(wins) / len(exits) if exits else None,
        "average_win": statistics.mean(wins) if wins else None,
        "average_loss": statistics.mean(losses) if losses else None,
        "expectancy_usd": statistics.mean(wins + losses) if exits else None,
        "profit_factor": sum(wins) / abs(sum(losses)) if losses and sum(losses) != 0 else None,
        "by_leg": {},
        "distinct_tickers": sorted({line["symbol"] for line in journal if line["action"] == "ENTER"}),
    }
    for line in exits:
        leg = report["trades"]["by_leg"].setdefault(line["leg"], {"closed": 0, "pnl": 0.0})
        leg["closed"] += 1
        leg["pnl"] += line["data"]["pnl"]
    report["decisions"] = {action: sum(1 for line in journal if line["action"] == action) for action in ACTIONS}
    return report


def metrics(args):
    report = summarise(read_equity(args.state_dir), read_journal(args.state_dir))
    pathlib.Path(args.out).write_text(json.dumps(report, indent=2) + "\n")
    print(f"wrote {args.out}")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    log_parser = commands.add_parser("log")
    log_parser.add_argument("--state-dir", required=True)
    log_parser.add_argument("--agent", required=True)
    log_parser.add_argument("--action", required=True, choices=ACTIONS)
    log_parser.add_argument("--symbol", default=None)
    log_parser.add_argument("--leg", default=None)
    log_parser.add_argument("--reason", required=True)
    log_parser.add_argument("--data", default="{}")
    log_parser.set_defaults(run=log)
    equity_parser = commands.add_parser("equity")
    equity_parser.add_argument("--state-dir", required=True)
    equity_parser.set_defaults(run=equity)
    metrics_parser = commands.add_parser("metrics")
    metrics_parser.add_argument("--state-dir", required=True)
    metrics_parser.add_argument("--out", required=True)
    metrics_parser.set_defaults(run=metrics)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
