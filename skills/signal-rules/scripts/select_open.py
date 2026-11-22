"""Add the stocks that are busiest at the open to the pre-market watchlist. Runs once a day, after the entry pass
of the first cycle before 10:30 that has no proposal.

Usage:
    python select_open.py --universe universe.json --snapshots open_snapshots.json \
        --watchlist watchlist.json --strategy strategy.json --cycle-id 2026-11-20T09:47 --out open.json

universe.json:       the scout's screened universe, [{"symbol", "market_cap", "prev_close", "avg_daily_turnover"}]
open_snapshots.json: one snapshot row per universe symbol taken after 09:45,
                     [{"symbol", "last", "open", "prev_close", "turnover", "volume_ratio" (optional)}]

The pre-market list stays as it is. This script only adds up to `open_select_add` names from outside it, ranked by
how much of a normal day's dollar turnover traded since the open. When the universe carries no average turnover,
the snapshot's volume ratio ranks instead. The exact relative-volume rule in signal_rules.py still decides whether
any name trades, so a name added here is a candidate, not a signal. Missing input means nothing is added.
"""
import argparse
import json
import pathlib


def load(path):
    file = pathlib.Path(path) if path else None
    return json.loads(file.read_text()) if file and file.exists() else None


def run(universe, snapshots, watchlist, rules, cycle_id):
    listed = {c["symbol"] for c in (watchlist or {}).get("candidates", [])}
    baseline = {row["symbol"]: row for row in universe or []}
    eligible, excluded = [], {}

    def exclude(reason):
        excluded[reason] = excluded.get(reason, 0) + 1

    for snap in snapshots or []:
        base = baseline.get(snap["symbol"])
        if snap["symbol"] in listed:
            exclude("already on the pre-market list")
        elif base is None:
            exclude("not in the universe")
        elif not snap.get("last") or snap["last"] < rules["min_price"]:
            exclude("price below the minimum")
        elif base["market_cap"] < rules["min_market_cap"]:
            exclude("market cap below USD 500M")
        elif not snap.get("open") or not snap.get("prev_close") \
                or abs(snap["open"] / snap["prev_close"] - 1) > rules["max_gap_pct"]:
            exclude("opening gap too large or unknown")
        elif not snap.get("turnover"):
            exclude("no turnover since the open")
        else:
            eligible.append((snap, base))

    by_turnover = [(snap["turnover"] / base["avg_daily_turnover"], snap, base)
                   for snap, base in eligible if base.get("avg_daily_turnover")]
    by_ratio = [(snap["volume_ratio"], snap, base) for snap, base in eligible if snap.get("volume_ratio")]
    method, scored = ("turnover_share", by_turnover) if by_turnover else ("volume_ratio", by_ratio)
    scored.sort(key=lambda item: item[0], reverse=True)
    added = [{"symbol": snap["symbol"], "market_cap": base["market_cap"], "score": round(score, 4)}
             for score, snap, base in scored[:rules["open_select_add"]]]
    return {"selected_at": cycle_id, "method": method if added else None, "added": added,
            "considered": len(snapshots or []), "scored": len(scored), "excluded": excluded}


def main():
    parser = argparse.ArgumentParser()
    for name in ("strategy", "cycle_id", "out"):
        parser.add_argument(f"--{name.replace('_', '-')}", dest=name, required=True)
    for name in ("universe", "snapshots", "watchlist"):
        parser.add_argument(f"--{name}")
    args = parser.parse_args()
    result = run(load(args.universe), load(args.snapshots), load(args.watchlist),
                 load(args.strategy)["orb"], args.cycle_id)
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"added {[a['symbol'] for a in result['added']]} by {result['method']}, {result['scored']} scored")


if __name__ == "__main__":
    main()
