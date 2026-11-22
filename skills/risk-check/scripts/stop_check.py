"""Watchdog check. Decides which positions to close and whether to halt trading.

Usage:
    python stop_check.py --account account.json --plan positions_plan.json \
        --limits limits.json --calendar calendar.json --out actions.json

The time and the half-day flag come from US Eastern time and the calendar. --now overrides the time for testing.

account.json: {"total_asset", "day_start_equity", "start_equity", "long_mv", "short_mv",
               "positions": [{"symbol", "qty" (negative = short), "cur_price", "vwap" (optional)}]}
Before the open no order is sent: closes are reported in deferred_closes and sent by the first run from 09:30.

plan:         {"US.AAPL": {"stop_price": 187.2, "vwap_exit": true}, ...} written by the Executor on entry.
              A position whose plan has "hold_until" later than today is the one exemption from the end-of-day
              flatten (the SPY holiday leg). Its stop, the daily loss stop and the kill switch still close it.
"""
import argparse
import json
import pathlib

import clock


def load(path):
    return json.loads(pathlib.Path(path).read_text())


def account_halt(account, limits, now_hhmm, half_day):
    """(reason, set_kill_switch) when every position must be closed, else (None, False)."""
    design, competition = limits["design"], limits["competition"]
    equity = account["total_asset"]
    if equity <= account["start_equity"] * (1 - design["kill_switch_drawdown_pct"]):
        return "kill switch: drawdown from starting balance", True
    maintenance = (competition["maintenance_margin_long"] * account["long_mv"]
                   + competition["maintenance_margin_short"] * abs(account["short_mv"]))
    if equity - maintenance < equity * design["min_liquidity_buffer_pct"]:
        return "kill switch: liquidity buffer too thin", True
    if equity <= account["day_start_equity"] * (1 - design["daily_loss_stop_pct"]):
        return "daily loss stop", False
    flatten_at = design["flatten_half_day_et"] if half_day else design["flatten_et"]
    if now_hhmm >= flatten_at:
        return "end-of-day flatten", False
    return None, False


def position_exit_reason(position, plan, now_hhmm):
    planned = plan.get(position["symbol"])
    if planned is None:
        return "no stop on file for this position"
    price, stop = position["cur_price"], planned["stop_price"]
    if position["qty"] > 0 and price <= stop:
        return "stop hit"
    if position["qty"] < 0 and price >= stop:
        return "stop hit"
    vwap = position.get("vwap")
    if planned.get("vwap_exit") and vwap and int(now_hhmm[3:]) % 30 < 10:
        if (position["qty"] > 0 and price < vwap) or (position["qty"] < 0 and price > vwap):
            return "price crossed VWAP against the position"
    return None


def held_overnight(position, plan, today):
    hold_until = (plan.get(position["symbol"]) or {}).get("hold_until")
    return bool(today and hold_until and str(hold_until) > today)


def run(account, plan, limits, now_hhmm, half_day, today=None):
    halt, set_kill_switch = account_halt(account, limits, now_hhmm, half_day)
    closes = []
    for position in account["positions"]:
        if position["qty"] == 0:
            continue
        flatten_only = halt == "end-of-day flatten" and held_overnight(position, plan, today)
        reason = (None if flatten_only else halt) or position_exit_reason(position, plan, now_hhmm)
        if reason:
            closes.append({
                "symbol": position["symbol"],
                "order_side": "sell" if position["qty"] > 0 else "buy",
                "qty": abs(position["qty"]),
                "reason": reason,
            })
    if now_hhmm < limits["design"]["open_et"]:
        return {"halt": halt, "set_kill_switch": set_kill_switch, "cancel_open_orders": False, "closes": [],
                "deferred_closes": closes}
    return {"halt": halt, "set_kill_switch": set_kill_switch, "cancel_open_orders": halt is not None, "closes": closes}


def main():
    parser = argparse.ArgumentParser()
    for name in ("account", "plan", "limits", "calendar", "out"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--now")
    args = parser.parse_args()
    date, now_hhmm = clock.now_et(args.now)
    kind = clock.session_kind(args.calendar, date)
    if kind == "closed":
        result = {"halt": "market closed today", "set_kill_switch": False, "cancel_open_orders": False, "closes": []}
    else:
        result = run(load(args.account), load(args.plan), load(args.limits), now_hhmm, kind == "half", date)
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"halt={result['halt']}, closes={len(result['closes'])}")


if __name__ == "__main__":
    main()
