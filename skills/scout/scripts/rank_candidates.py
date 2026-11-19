"""Rank pre-market snapshots into the day's watchlist.

Usage:
    python rank_candidates.py --snapshots snapshots.json --strategy strategy.json --top 10 --out ranked.json

snapshots.json: [{"symbol", "price", "prev_close", "market_cap", "pre_market_price", "pre_market_volume"}]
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


def main():
    parser = argparse.ArgumentParser()
    for name in ("snapshots", "strategy", "out"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args()
    result = run(load(args.snapshots), load(args.strategy)["orb"], args.top)
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result['candidates'])} candidates, {len(result['dropped'])} dropped")


if __name__ == "__main__":
    main()
