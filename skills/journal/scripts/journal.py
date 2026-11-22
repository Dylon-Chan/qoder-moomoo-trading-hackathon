"""Append one decision to the journal, or summarise performance.

    python journal.py log --state-dir $STATE_DIR --agent executor --action ENTER \
        --symbol US.NVDA --leg orb --reason "ticket approved" --data '{"qty": 100, "fill": 146.3}'
    python journal.py signals --state-dir $STATE_DIR --agent trader-strategist --signals signals.json --part 1115
    python journal.py scout --state-dir $STATE_DIR --agent trader-analyst --ranked ranked.json --part 0900
    python journal.py equity --state-dir $STATE_DIR
    python journal.py metrics --state-dir $STATE_DIR --out report.json
    python journal.py show --state-dir $STATE_DIR --date 2026-11-18

Each run appends to its own file, <state-dir>/journal/<date>/<agent>.<part>.jsonl, so
no session edits another's file and no file grows through the day. The equity curve is
<state-dir>/equity.csv with rows "date,equity" for each session's close.
Closed trades are journal lines with action EXIT and data {"pnl": ..., "risk_usd": ..., "order_id": ...}.
An order_id logged by two sessions is one trade.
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


def append(state_dir, agent, part, entries):
    """Append (action, symbol, leg, reason, data) entries to this run's journal file. Returns the path."""
    now = datetime.datetime.now(NEW_YORK)
    name = f"{agent}.{part}.jsonl" if part else f"{agent}.jsonl"
    path = pathlib.Path(state_dir) / "journal" / str(now.date()) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        for action, symbol, leg, reason, data in entries:
            handle.write(json.dumps({"ts_et": now.isoformat(timespec="seconds"), "agent": agent, "action": action,
                                     "symbol": symbol, "leg": leg, "reason": reason, "data": data}) + "\n")
    return path


def log(args):
    path = append(args.state_dir, args.agent, args.part,
                  [(args.action, args.symbol, args.leg, args.reason, json.loads(args.data))])
    print(f"logged {args.action} to {path}")


def signal_entries(signals):
    """One PROPOSE per proposal and one SKIP per skip, with the script's own numbers as data."""
    cycle = signals.get("cycle_id")
    entries = [("PROPOSE", p["symbol"], p["leg"], p["thesis"],
                {"cycle_id": cycle, "side": p["side"], "entry_ref_price": p["entry_ref_price"],
                 "stop_price": p["stop_price"], "inputs": p.get("inputs", {})})
               for p in signals.get("proposals", [])]
    entries += [("SKIP", s["symbol"], s["leg"], s["reason"], {"cycle_id": cycle} | s.get("evidence", {}))
                for s in signals.get("skipped", [])]
    return entries


def scout_entries(ranked, list_up_to=5):
    """One SCOUT per kept symbol, and one NOTE that counts the drops by reason.

    A reason that drops at most `list_up_to` symbols also names them, so a rare drop such as bad data stays
    visible while the hundreds of routine drops cost one short line instead of one line each.
    """
    entries = [("SCOUT", c["symbol"], None, "selected by ranking script",
                {k: c[k] for k in ("pre_market_change_pct", "pre_market_dollar_volume", "score") if k in c})
               for c in ranked.get("candidates", [])]
    by_reason = {}
    for drop in ranked.get("dropped", []):
        by_reason.setdefault(drop["reason"], []).append(drop["symbol"])
    summary = {reason: {"count": len(symbols)} | ({"symbols": symbols} if len(symbols) <= list_up_to else {})
               for reason, symbols in by_reason.items()}
    total = sum(len(symbols) for symbols in by_reason.values())
    entries.append(("NOTE", None, None, f"scout dropped {total} symbols", {"dropped_by_reason": summary}))
    return entries


def log_scout(args):
    entries = scout_entries(json.loads(pathlib.Path(args.ranked).read_text()))
    path = append(args.state_dir, args.agent, args.part, entries)
    print(f"logged {len(entries)} lines to {path}")


def log_signals(args):
    entries = signal_entries(json.loads(pathlib.Path(args.signals).read_text()))
    path = append(args.state_dir, args.agent, args.part, entries)
    print(f"logged {len(entries)} lines to {path}")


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
    for path in sorted((state_dir / "journal").glob(f"*/*{WATCHDOG}*.jsonl")):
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


def read_journal(state_dir, date="*"):
    lines = []
    for path in sorted((pathlib.Path(state_dir) / "journal").glob(f"{date}/*.jsonl")):
        lines += [line for line in parse_lines(path.read_text()) if "ts_et" in line and "action" in line]
    return sorted(lines, key=lambda line: line["ts_et"])


def show(args):
    """Print one day's decisions in time order. Routine watchdog notes are left out unless --all."""
    for line in read_journal(args.state_dir, args.date):
        routine = str(line.get("agent", "")).endswith(WATCHDOG) and line["action"] in ("NOTE", "SKIP")
        if args.all or not routine:
            print(json.dumps(line))


def closed_trades(journal):
    """EXIT lines with a P&L, one per closing order. Two sessions that log the same order count once."""
    exits, seen = [], set()
    for line in journal:
        if line["action"] != "EXIT" or "pnl" not in line["data"]:
            continue
        order_id = line["data"].get("order_id")
        if order_id is not None:
            if str(order_id) in seen:
                continue
            seen.add(str(order_id))
        exits.append(line)
    return exits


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

    exits = closed_trades(journal)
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
    log_parser.add_argument("--part", default=None, help="this run's file suffix, e.g. the cycle time 1115")
    log_parser.set_defaults(run=log)
    signals_parser = commands.add_parser("signals", help="log every proposal and skip in a signals.json")
    signals_parser.add_argument("--state-dir", required=True)
    signals_parser.add_argument("--agent", required=True)
    signals_parser.add_argument("--signals", required=True)
    signals_parser.add_argument("--part", default=None)
    signals_parser.set_defaults(run=log_signals)
    scout_parser = commands.add_parser("scout", help="log a ranked.json: one SCOUT per pick, one NOTE for the drops")
    scout_parser.add_argument("--state-dir", required=True)
    scout_parser.add_argument("--agent", required=True)
    scout_parser.add_argument("--ranked", required=True)
    scout_parser.add_argument("--part", default=None)
    scout_parser.set_defaults(run=log_scout)
    equity_parser = commands.add_parser("equity")
    equity_parser.add_argument("--state-dir", required=True)
    equity_parser.set_defaults(run=equity)
    metrics_parser = commands.add_parser("metrics")
    metrics_parser.add_argument("--state-dir", required=True)
    metrics_parser.add_argument("--out", required=True)
    metrics_parser.set_defaults(run=metrics)
    show_parser = commands.add_parser("show")
    show_parser.add_argument("--state-dir", required=True)
    show_parser.add_argument("--date", required=True)
    show_parser.add_argument("--all", action="store_true")
    show_parser.set_defaults(run=show)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
