"""Deterministic entry rules. Turns market data into trade proposals.

Usage:
    python signal_rules.py --market market.json --strategy strategy.json --calendar calendar.json \
        --entered plan.json --out signals.json

--entered is the day's plan file, keyed by every symbol the Executor has entered today. A breakout is traded
once per symbol per day, so those symbols are skipped and do not take a candidate slot. A missing file means none.

market.json:
    {"cycle_id": "2026-11-18T10:00",
     "symbols": {"US.NVDA": {
         "market_cap": 3.1e12, "prev_close": 140.0, "last": 146.2,
         "day_volume": 9.1e6, "day_turnover": 1.32e9,
         "opening_bar": {"open": 143.0, "high": 145.5, "low": 142.6, "close": 145.1, "volume": 5.2e6},
         "daily_bars": [{"high", "low", "close", "volume"}, ... 15 most recent completed sessions, oldest first],
         "opening_volume_history": [optional: same-window volume for each of the last 14 sessions]}},
     "spy": {"prev_close": 590.0, "price_1000": 591.2, "last": 592.0},
     "spy_holiday": {"last": 592.0}}

`quote_time` per symbol is optional: the quote's update time in epoch milliseconds, echoed into the evidence.

Leg "orb": opening-range breakout on stocks in play. Leg "spy_close": SPY last half hour.
Leg "spy_holiday": SPY bought near the close of the session before a market holiday and held to the next
session's flatten. The calendar decides the day; on that day the spy_close leg is skipped.

Every skip carries `evidence`: the numbers the rule compared, so a skip can be checked after the fact.
"""
import argparse
import json
import pathlib

import clock


def load(path):
    return json.loads(pathlib.Path(path).read_text())


def atr(daily_bars, periods=14):
    ranges = []
    for previous, bar in zip(daily_bars, daily_bars[1:]):
        ranges.append(max(bar["high"] - bar["low"],
                          abs(bar["high"] - previous["close"]),
                          abs(bar["low"] - previous["close"])))
    recent = ranges[-periods:]
    return sum(recent) / len(recent)


def relative_volume(data, average_daily_volume, rules):
    """(score, passes). Exact when the 14-day same-window history is supplied, else a share-of-daily-volume proxy."""
    opening_volume = data["opening_bar"]["volume"]
    history = data.get("opening_volume_history")
    if history:
        score = opening_volume / (sum(history) / len(history))
        return score, score >= rules["min_relative_volume"]
    share = opening_volume / average_daily_volume
    return share / rules["min_opening_volume_share"], share >= rules["min_opening_volume_share"]


def screen_orb(symbol, data, rules):
    """Return (candidate, None, evidence) for a stock in play, or (None, reason, evidence)."""
    bar = data["opening_bar"]
    daily = data["daily_bars"]
    average_volume = sum(b["volume"] for b in daily[-14:]) / len(daily[-14:])
    atr14 = atr(daily)
    gap = bar["open"] / data["prev_close"] - 1
    if bar["open"] < rules["min_price"]:
        return None, "opening price below the minimum", {"open": bar["open"], "min_price": rules["min_price"]}
    if data["market_cap"] < rules["min_market_cap"]:
        return None, "market cap below USD 500M", {"market_cap": data["market_cap"]}
    if average_volume < rules["min_avg_daily_volume"]:
        return None, "average daily volume too low", {"avg_daily_volume": round(average_volume),
                                                      "min_avg_daily_volume": rules["min_avg_daily_volume"]}
    if atr14 < rules["min_atr"]:
        return None, "ATR too low", {"atr14": round(atr14, 4), "min_atr": rules["min_atr"]}
    if abs(gap) > rules["max_gap_pct"]:
        return None, "opening gap too large", {"gap_pct": round(gap * 100, 2), "max_gap_pct": rules["max_gap_pct"] * 100}
    if bar["close"] == bar["open"]:
        return None, "opening bar is a doji", {"open": bar["open"], "close": bar["close"]}
    score, passes = relative_volume(data, average_volume, rules)
    exact = bool(data.get("opening_volume_history"))
    volume = {"relative_volume": round(score, 2), "threshold": rules["min_relative_volume"] if exact else 1.0,
              "method": "exact" if exact else "share_of_daily_volume", "opening_volume": bar["volume"]}
    if not passes:
        return None, "relative volume below the threshold", volume
    return {"symbol": symbol, "data": data, "atr": atr14, "relative_volume": round(score, 2),
            "side": "long" if bar["close"] > bar["open"] else "short"}, None, volume


def trigger_orb(candidate, rules):
    """Return (proposal, None, evidence) when the breakout is live, or (None, reason, evidence)."""
    data, side = candidate["data"], candidate["side"]
    bar, last = data["opening_bar"], data["last"]
    vwap = data["day_turnover"] / data["day_volume"]
    stop_distance = rules["stop_atr_multiple"] * candidate["atr"]
    level = bar["high"] if side == "long" else bar["low"]
    beyond = last - level if side == "long" else level - last
    evidence = {"side": side, "last": last, "breakout_level": level, "range_high": bar["high"],
                "range_low": bar["low"], "vwap": round(vwap, 4), "beyond": round(beyond, 4),
                "max_beyond": round(rules["max_chase_stop_fraction"] * stop_distance, 4),
                "relative_volume": candidate["relative_volume"]}
    if "quote_time" in data:
        evidence["quote_time"] = data["quote_time"]
    if beyond <= 0:
        return None, "no breakout yet", evidence
    if (side == "long" and last <= vwap) or (side == "short" and last >= vwap):
        return None, "price on the wrong side of VWAP", evidence
    if beyond > rules["max_chase_stop_fraction"] * stop_distance:
        return None, "price already too far past the range", evidence
    if side == "short" and last / data["prev_close"] - 1 <= -rules["short_block_day_drop_pct"]:
        return None, "short blocked: down 10% on the day", evidence | {"day_change_pct": round((last / data["prev_close"] - 1) * 100, 2)}
    stop = last - stop_distance if side == "long" else last + stop_distance
    direction = "above" if side == "long" else "below"
    return {
        "id": f"orb-{candidate['symbol']}",
        "leg": "orb",
        "symbol": candidate["symbol"],
        "side": side,
        "entry_ref_price": last,
        "stop_price": round(stop, 2),
        "price": last,
        "market_cap": data["market_cap"],
        "thesis": f"Stock in play (relative volume {candidate['relative_volume']}x) broke {direction} its opening range with VWAP confirming.",
        "invalidation": "Price reaches the stop, crosses VWAP at a half-hour check, or the session reaches the flatten time.",
        "inputs": {"range_high": bar["high"], "range_low": bar["low"], "vwap": round(vwap, 4),
                   "atr14": round(candidate["atr"], 4), "relative_volume": candidate["relative_volume"]},
    }, None, evidence


def spy_close_proposal(spy, rules, half_day):
    if half_day:
        return None, "no 15:30 window on a half day", {}
    first_half_hour = spy["price_1000"] / spy["prev_close"] - 1
    rest_of_day = spy["last"] / spy["prev_close"] - 1
    evidence = {"prev_close": spy["prev_close"], "price_1000": spy["price_1000"], "last": spy["last"],
                "first_half_hour_return": round(first_half_hour, 5), "rest_of_day_return": round(rest_of_day, 5)}
    if first_half_hour == 0 or rest_of_day == 0 or (first_half_hour > 0) != (rest_of_day > 0):
        return None, "first half hour and rest of day disagree", evidence
    side = "long" if first_half_hour > 0 else "short"
    last = spy["last"]
    stop = last * (1 - rules["stop_pct"] if side == "long" else 1 + rules["stop_pct"])
    return {
        "id": "spy-close",
        "leg": "spy_close",
        "symbol": rules["symbol"],
        "side": side,
        "entry_ref_price": last,
        "stop_price": round(stop, 2),
        "price": last,
        "market_cap": None,
        "thesis": "First half hour and rest-of-day returns agree, so the last half hour tends to continue the move.",
        "invalidation": "SPY moves 0.3% against the position, or the session reaches the flatten time.",
        "inputs": {"first_half_hour_return": round(first_half_hour, 5), "rest_of_day_return": round(rest_of_day, 5)},
    }, None, evidence


def spy_holiday_proposal(spy, rules, hold_until):
    """A long held through the market holiday, or a skip. `hold_until` is None unless tomorrow is a holiday."""
    if hold_until is None:
        return None, "not the session before a market holiday", {}
    last = spy["last"]
    return {
        "id": "spy-holiday",
        "leg": "spy_holiday",
        "symbol": rules["symbol"],
        "side": "long",
        "entry_ref_price": last,
        "stop_price": round(last * (1 - rules["stop_pct"]), 2),
        "price": last,
        "market_cap": None,
        "hold_until": hold_until,
        "thesis": "The session before a market holiday and the overnight gap have both earned more than an average day.",
        "invalidation": f"SPY falls {rules['stop_pct'] * 100:g}% from entry once the market trades, or the {hold_until} flatten.",
        "inputs": {"last": last, "hold_until": hold_until},
    }, None, {"last": last, "hold_until": hold_until}


def skip(symbol, leg, reason, evidence=None):
    return {"symbol": symbol, "leg": leg, "reason": reason, "evidence": evidence or {}}


def run(market, strategy, entered=()):
    proposals, skipped = [], []
    candidates = []
    for symbol, data in market.get("symbols", {}).items():
        if symbol in entered:
            skipped.append(skip(symbol, "orb", "already entered today"))
            continue
        candidate, reason, evidence = screen_orb(symbol, data, strategy["orb"])
        if reason:
            skipped.append(skip(symbol, "orb", reason, evidence))
        else:
            candidates.append(candidate)
    candidates.sort(key=lambda c: c["relative_volume"], reverse=True)
    for rank, candidate in enumerate(candidates):
        if rank >= strategy["orb"]["max_candidates"]:
            skipped.append(skip(candidate["symbol"], "orb", "outside the top candidates by relative volume",
                                {"relative_volume": candidate["relative_volume"], "rank": rank + 1,
                                 "max_candidates": strategy["orb"]["max_candidates"]}))
            continue
        proposal, reason, evidence = trigger_orb(candidate, strategy["orb"])
        if reason:
            skipped.append(skip(candidate["symbol"], "orb", reason, evidence))
        else:
            proposals.append(proposal)
    hold_until = market.get("hold_until")
    if "spy" in market:
        if hold_until:
            skipped.append(skip(strategy["spy_close"]["symbol"], "spy_close",
                                "the holiday leg trades SPY today", {"hold_until": hold_until}))
        else:
            proposal, reason, evidence = spy_close_proposal(market["spy"], strategy["spy_close"],
                                                            market.get("half_day", False))
            if reason:
                skipped.append(skip(strategy["spy_close"]["symbol"], "spy_close", reason, evidence))
            else:
                proposals.append(proposal)
    if "spy_holiday" in market:
        proposal, reason, evidence = spy_holiday_proposal(market["spy_holiday"], strategy["spy_holiday"], hold_until)
        if reason:
            skipped.append(skip(strategy["spy_holiday"]["symbol"], "spy_holiday", reason, evidence))
        else:
            proposals.append(proposal)
    return {"cycle_id": market["cycle_id"], "proposals": proposals, "skipped": skipped}


def main():
    parser = argparse.ArgumentParser()
    for name in ("market", "strategy", "calendar", "out"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--entered")
    parser.add_argument("--now")
    args = parser.parse_args()
    market = load(args.market)
    entered_file = pathlib.Path(args.entered) if args.entered else None
    entered = set(load(entered_file)) if entered_file and entered_file.exists() else set()
    date, _ = clock.now_et(args.now)
    kind = clock.session_kind(args.calendar, date)
    if kind == "closed":
        result = {"cycle_id": market["cycle_id"], "proposals": [], "skipped": [skip(None, None, "market closed today")]}
    else:
        result = run(market | {"half_day": kind == "half", "hold_until": clock.hold_until(args.calendar, date)},
                     load(args.strategy), entered)
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result['proposals'])} proposals, {len(result['skipped'])} skipped")


if __name__ == "__main__":
    main()
