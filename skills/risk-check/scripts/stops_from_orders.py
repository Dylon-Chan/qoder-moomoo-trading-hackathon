"""Recover entry stops from order history text, as a fallback for the plan file.

Usage:
    python stops_from_orders.py --orders orders.json --plan $STATE_DIR/plan/<date>.json \
        --plan-dir $STATE_DIR/plan --out plan.json

orders.json is the sim_trade_history_order_list result (or its data.orders list).
An entry order's text is "<key> stop=<price> vwap=<0|1>". The plan file the
Executor wrote wins where present; order text fills any symbol missing from it,
so a stop still reaches the Watchdog when the plan file did not persist.

--plan-dir carries a held position forward: an entry in an earlier day's plan file whose "hold_until" is
today or later is added too, so the SPY holiday leg bought before the holiday keeps its stop on the next
session instead of being closed as having no stop on file. Today's plan file still wins.
"""
import argparse
import json
import pathlib
import re

import clock

STOP_RE = re.compile(r"\bstop=(\d+(?:\.\d+)?)")
VWAP_RE = re.compile(r"\bvwap=([01])")


def load(path):
    file = pathlib.Path(path)
    return json.loads(file.read_text()) if file.exists() else {}


def orders_list(orders):
    if isinstance(orders, dict):
        orders = orders.get("data", orders)
        return orders.get("orders", [])
    return orders or []


def stop_from_text(text):
    if not text:
        return None
    match = STOP_RE.search(text)
    if not match:
        return None
    vwap = VWAP_RE.search(text)
    return {"stop_price": float(match.group(1)), "vwap_exit": bool(int(vwap.group(1))) if vwap else True}


def code(symbol):
    return symbol if symbol.startswith("US.") else f"US.{symbol}"


def carried_holds(plan_dir, today):
    """{symbol: entry} from earlier plan files whose hold_until is today or later. Newer files win.

    An unreadable folder or file carries nothing rather than failing: the Watchdog must still run its checks.
    """
    holds = {}
    try:
        paths = sorted(pathlib.Path(plan_dir).glob("*.json"), reverse=True)
    except OSError:
        return holds
    for path in paths:
        if path.stem >= today:
            continue
        try:
            entries = json.loads(path.read_text())
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        for symbol, entry in entries.items() if isinstance(entries, dict) else ():
            if isinstance(entry, dict) and str(entry.get("hold_until", "")) >= today:
                holds.setdefault(symbol, entry)
    return holds


def run(orders, plan, holds=None):
    enriched = dict(plan)
    for symbol, entry in (holds or {}).items():
        enriched.setdefault(symbol, entry)
    for order in orders_list(orders):
        parsed = stop_from_text(order.get("text"))
        if parsed is not None:
            enriched.setdefault(code(order["symbol"]), parsed)
    return enriched


def main():
    parser = argparse.ArgumentParser()
    for name in ("orders", "plan", "out"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--plan-dir")
    parser.add_argument("--now")
    args = parser.parse_args()
    today, _ = clock.now_et(args.now)
    holds = carried_holds(args.plan_dir, today) if args.plan_dir else {}
    result = run(load(args.orders), load(args.plan), holds)
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result)} stops on file")


if __name__ == "__main__":
    main()