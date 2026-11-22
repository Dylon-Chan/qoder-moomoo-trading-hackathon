"""Pre-trade risk gate. Turns proposals into approved tickets or rejections.

Usage:
    python risk_check.py --proposals signals.json --account account.json \
        --limits limits.json --kill-switch kill_switch.json --calendar calendar.json --out tickets.json

The time is taken in US Eastern from the system clock. --now overrides it for testing.

account.json: {"total_asset", "day_start_equity", "start_equity", "orders_today",
               "positions": [{"symbol", "qty" (negative = short), "cur_price"}]}
A proposal:   {"id", "leg" ("orb"|"spy_close"|"spy_holiday"), "symbol", "side" ("long"|"short"), "entry_ref_price",
               "stop_price", "price", "market_cap" (null for an ETF), "hold_until" (spy_holiday only)}

The spy_holiday leg is held overnight, so it is sized by a fixed share of equity (spy_holiday_notional_pct),
not by the risk budget: no stop can act while the market is closed. Its notional is also capped by
max_overnight_gross_pct, the gross exposure allowed after the flatten, so nothing is held on margin overnight.
"""
import argparse
import json
import math
import pathlib

import clock


def load(path):
    return json.loads(pathlib.Path(path).read_text())


def halt_reason(account, limits, kill_switch):
    """A reason that blocks every new entry this cycle, or None."""
    design = limits["design"]
    if kill_switch.get("active"):
        return f"kill switch active: {kill_switch.get('reason', 'no reason recorded')}"
    equity = account["total_asset"]
    if equity <= account["start_equity"] * (1 - design["kill_switch_drawdown_pct"]):
        return "drawdown from starting balance reached the kill-switch level"
    if equity <= account["day_start_equity"] * (1 - design["daily_loss_stop_pct"]):
        return "daily loss stop reached"
    return None


def size_proposal(proposal, account, limits, open_symbols, gross_exposure, orders_used, now_hhmm, half_day=False):
    """Return (ticket, None) when approved or (None, reason) when rejected."""
    design, competition = limits["design"], limits["competition"]
    equity = account["total_asset"]
    entry, stop = proposal["entry_ref_price"], proposal["stop_price"]
    side = proposal["side"]

    opens, closes = design["entry_windows_et"][proposal["leg"]]
    if half_day:
        closes = min(closes, design["entry_window_close_half_day_et"].get(proposal["leg"], closes))
    if not opens <= now_hhmm < closes:
        return None, f"outside the {opens}-{closes} ET entry window"
    if proposal["price"] < max(design["min_price"], competition["min_price"]):
        return None, "price below the minimum"
    if proposal["market_cap"] is not None and proposal["market_cap"] < competition["min_market_cap"]:
        return None, "market cap below USD 500M"
    if proposal["symbol"] in open_symbols:
        return None, "already holding this symbol"
    if len(open_symbols) >= design["max_open_positions"]:
        return None, "maximum open positions reached"
    if orders_used + 2 > design["max_orders_per_day"]:
        return None, "daily order budget used up"

    stop_distance = entry - stop if side == "long" else stop - entry
    if stop_distance <= 0:
        return None, "stop is on the wrong side of the entry"
    if stop_distance / entry < design["min_stop_distance_pct"]:
        return None, "stop too close for 5-minute polling"

    by_risk = equity * design["risk_per_trade_pct"] / stop_distance
    # The competition cap is a share of the starting balance, not of today's equity.
    position_cap = min(equity * design["max_position_pct"],
                       account["start_equity"] * competition["max_single_stock_pct"])
    by_position = position_cap / entry
    by_exposure = (equity * design["max_gross_exposure_pct"] - gross_exposure) / entry
    caps = [by_risk, by_position, by_exposure]
    if proposal["leg"] == "spy_holiday":
        # Only this position survives the flatten, so its notional is the overnight gross exposure.
        caps = [equity * design["spy_holiday_notional_pct"] / entry,
                equity * design["max_overnight_gross_pct"] / entry, by_position, by_exposure]
    qty = math.floor(min(caps))
    if qty < 1:
        return None, "size rounds to zero after the caps"

    slip = design["entry_slippage_pct"]
    limit_price = round(entry * (1 + slip if side == "long" else 1 - slip), 2)
    ticket = {
        "proposal_id": proposal["id"],
        "leg": proposal["leg"],
        "symbol": proposal["symbol"],
        "side": side,
        "qty": qty,
        "limit_price": limit_price,
        "stop_price": stop,
        "risk_usd": round(qty * stop_distance, 2),
        "notional_usd": round(qty * entry, 2),
    }
    if proposal.get("hold_until"):
        ticket["hold_until"] = proposal["hold_until"]
    return ticket, None


def run(signals, account, limits, kill_switch, now_hhmm, half_day=False):
    cycle_id = signals["cycle_id"]
    result = {"cycle_id": cycle_id, "approved": [], "rejected": [], "halt": None}
    halt = halt_reason(account, limits, kill_switch)
    if halt:
        result["halt"] = halt
        result["rejected"] = [{"proposal_id": p["id"], "symbol": p["symbol"], "reason": halt} for p in signals["proposals"]]
        return result

    open_symbols = {p["symbol"] for p in account["positions"] if p["qty"] != 0}
    gross = sum(abs(p["qty"]) * p["cur_price"] for p in account["positions"])
    orders_used = account["orders_today"]
    for proposal in signals["proposals"]:
        ticket, reason = size_proposal(proposal, account, limits, open_symbols, gross, orders_used, now_hhmm, half_day)
        if reason:
            result["rejected"].append({"proposal_id": proposal["id"], "symbol": proposal["symbol"], "reason": reason})
            continue
        ticket["key"] = f"{cycle_id}-{ticket['symbol']}-{ticket['leg']}"
        result["approved"].append(ticket)
        open_symbols.add(ticket["symbol"])
        gross += ticket["notional_usd"]
        orders_used += 2
    return result


def main():
    parser = argparse.ArgumentParser()
    for name in ("proposals", "account", "limits", "kill-switch", "calendar", "out"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--now")
    args = parser.parse_args()
    date, now_hhmm = clock.now_et(args.now)
    signals = load(args.proposals)
    session = clock.session_kind(args.calendar, date)
    if session == "closed":
        result = {"cycle_id": signals["cycle_id"], "approved": [], "halt": "market closed today", "rejected": [
            {"proposal_id": p["id"], "symbol": p["symbol"], "reason": "market closed today"} for p in signals["proposals"]]}
    else:
        switch_file = pathlib.Path(args.kill_switch)
        # An unreadable kill switch is treated as set: never trade when the state store is not visible.
        kill_switch = load(switch_file) if switch_file.exists() else {"active": True, "reason": "kill switch file not found"}
        result = run(signals, load(args.account), load(args.limits), kill_switch, now_hhmm, session == "half")
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result['approved'])} approved, {len(result['rejected'])} rejected, halt={result['halt']}")


if __name__ == "__main__":
    main()
