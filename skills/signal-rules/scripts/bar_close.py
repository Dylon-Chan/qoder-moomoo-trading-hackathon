"""Read the close of one intraday bar from a 15-minute kline response.

Usage:
    python bar_close.py --kline spy_today.json --date 2026-11-18 --time 10:00 --out spy_1000.json

Intraday bars are labelled by their close time, so the bar timestamped 10:00 ET closes at 10:00.
Returns {"price_1000": <close>} for --time 10:00. Fails if that bar is absent, so a missing price is never guessed.
"""
import argparse
import datetime
import json
import pathlib
import sys

from opening_history import ET, bars_list, load


def close_at(payload, date, hhmm):
    for bar in bars_list(payload):
        time_key = bar.get("time_key")
        if time_key is None or bar.get("close") is None:
            continue
        moment = datetime.datetime.fromtimestamp(time_key / 1000, ET)
        if moment.date().isoformat() == date and moment.strftime("%H:%M") == hhmm:
            return bar["close"]
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--kline", required=True)
    parser.add_argument("--date", required=True)
    parser.add_argument("--time", default="10:00")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    close = close_at(load(args.kline), args.date, args.time)
    if close is None:
        sys.exit(f"no {args.time} ET bar on {args.date}")
    key = "price_" + args.time.replace(":", "")
    pathlib.Path(args.out).write_text(json.dumps({key: close}) + "\n")
    print(f"{key} = {close}")


if __name__ == "__main__":
    main()
