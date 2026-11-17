"""Extract the last sessions' opening-range volumes from a 15-minute kline response.

Usage:
    python opening_history.py --kline history.json --days 14 --out history_vol.json

history.json is the quote_history_kline result (or its data.kline_list / a bare list of bars).
Intraday bars are labelled by their close time, so the 09:30-09:45 opening range is the 09:45 ET bar.
Returns {"opening_volume_history": [volumes, oldest session first]} for the most recent `days` sessions.
"""
import argparse
import datetime
import json
import pathlib
import zoneinfo

ET = zoneinfo.ZoneInfo("America/New_York")


def load(path):
    return json.loads(pathlib.Path(path).read_text())


def bars_list(payload):
    if isinstance(payload, dict):
        data = payload.get("data", payload)
        return data.get("kline_list", [])
    return payload or []


def opening_volumes(payload, days=14):
    by_date = {}
    for bar in bars_list(payload):
        time_key = bar.get("time_key")
        if time_key is None:
            continue
        moment = datetime.datetime.fromtimestamp(time_key / 1000, ET)
        if moment.strftime("%H:%M") != "09:45":
            continue
        if not bar.get("volume"):
            continue
        by_date[moment.date().isoformat()] = bar["volume"]
    return [by_date[date] for date in sorted(by_date)[-days:]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--kline", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--days", type=int, default=14)
    args = parser.parse_args()
    result = {"opening_volume_history": opening_volumes(load(args.kline), args.days)}
    pathlib.Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result['opening_volume_history'])} opening-range volumes")


if __name__ == "__main__":
    main()
