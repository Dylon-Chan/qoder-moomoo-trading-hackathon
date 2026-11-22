"""Rank pre-market snapshots into the day's watchlist.

Usage:
    python rank_candidates.py --snapshots snapshots.json --strategy strategy.json --top 10 --out ranked.json \
        --universe-out universe.json --watchlist-out watchlist.json

snapshots.json: [{"symbol", "price", "prev_close", "market_cap", "pre_market_price", "pre_market_volume",
                  "avg_daily_turnover" (optional: the screener's 5-day average turnover)}]
--universe-out writes every snapshot symbol with the numbers the open-time selection needs, numbers only.
--watchlist-out writes the candidates alone. It is the file to persist: ranked.json also lists every drop,
which only the journal needs, and copying hundreds of drops through the Write tool costs the scout minutes.
Ranks by absolute pre-market move times pre-market turnover (dollar volume over market cap), after the
eligibility filters. Turnover measures activity against the stock's own size, so a mega-cap on an ordinary
morning does not crowd out a mid-cap that is being repriced.
"""
import argparse
import json
import pathlib


def load(path):
    return json.loads(pathlib.Path(path).read_text())


def run(snapshots, rules, top):
    kept, dropped = [], []
    for snap in snapshots:
        price = snap["pre_market_price"] or snap["price"]
        if price < rules["min_price"]:
            dropped.append({"symbol": snap["symbol"], "reason": "price below the minimum"})
        elif snap["market_cap"] < rules["min_market_cap"]:
            dropped.append({"symbol": snap["symbol"], "reason": "market cap below USD 500M"})
        elif not snap["pre_market_volume"]:
            dropped.append({"symbol": snap["symbol"], "reason": "no pre-market volume"})
        elif price * snap["pre_market_volume"] < rules["min_pre_market_dollar_volume"]:
            dropped.append({"symbol": snap["symbol"], "reason": "pre-market dollar volume too low"})
        elif abs(price / snap["prev_close"] - 1) > rules["max_pre_market_move"]:
            dropped.append({"symbol": snap["symbol"], "reason": "pre-market move too large to be a real quote"})
        else:
            move = price / snap["prev_close"] - 1
            kept.append({
                "symbol": snap["symbol"],
                "pre_market_change_pct": round(move * 100, 2),
                "pre_market_dollar_volume": round(price * snap["pre_market_volume"]),
                "market_cap": snap["market_cap"],
                "score": abs(move) * price * snap["pre_market_volume"] / snap["market_cap"],
            })
    kept.sort(key=lambda item: item["score"], reverse=True)
    return {"candidates": kept[:top], "dropped": dropped + [
        {"symbol": item["symbol"], "reason": "outside the top by pre-market activity"} for item in kept[top:]]}


def universe(snapshots):
    return [{"symbol": snap["symbol"], "market_cap": snap["market_cap"], "prev_close": snap["prev_close"],
             "avg_daily_turnover": snap.get("avg_daily_turnover")} for snap in snapshots]


def main():
    parser = argparse.ArgumentParser()
    for name in ("snapshots", "strategy", "out"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--universe-out")
    parser.add_argument("--watchlist-out")
    args = parser.parse_args()
    snapshots = load(args.snapshots)
    result = run(snapshots, load(args.strategy)["orb"], args.top)
    if args.universe_out:
        pathlib.Path(args.universe_out).write_text(json.dumps(universe(snapshots)) + "\n")
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    if args.watchlist_out:
        pathlib.Path(args.watchlist_out).write_text(json.dumps({"candidates": result["candidates"]}, indent=2) + "\n")
    print(f"{len(result['candidates'])} candidates, {len(result['dropped'])} dropped")


if __name__ == "__main__":
    main()
