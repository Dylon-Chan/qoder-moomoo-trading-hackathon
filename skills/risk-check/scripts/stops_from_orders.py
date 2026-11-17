"""Recover entry stops from order history text, as a fallback for the plan file.

Usage:
    python stops_from_orders.py --orders orders.json --plan $STATE_DIR/plan/<date>.json --out plan.json

orders.json is the sim_trade_history_order_list result (or its data.orders list).
An entry order's text is "<key> stop=<price> vwap=<0|1>". The plan file the
Executor wrote wins where present; order text fills any symbol missing from it,
so a stop still reaches the Watchdog when the plan file did not persist.
"""
import argparse
import json
import pathlib
import re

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


def run(orders, plan):
    enriched = dict(plan)
    for order in orders_list(orders):
        parsed = stop_from_text(order.get("text"))
        if parsed is not None:
            enriched.setdefault(code(order["symbol"]), parsed)
    return enriched


def main():
    parser = argparse.ArgumentParser()
    for name in ("orders", "plan", "out"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()
    result = run(load(args.orders), load(args.plan))
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result)} stops on file")


if __name__ == "__main__":
    main()