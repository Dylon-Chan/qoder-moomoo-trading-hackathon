"""Keep the day's static kline cache as one small file per symbol.

Usage:
    python static_cache.py merge --dir $STATE_DIR/cycles/<date>.static --legacy $STATE_DIR/cycles/<date>.static.json \
        --out static.json
    python static_cache.py stage --static static.json --dir $STATE_DIR/cycles/<date>.static \
        --out-dir $SAVE/cycles/<date>.static

`merge` reads every <symbol>.json in --dir into one {"US.NVDA": {...}} file. A missing --dir gives {}.
--legacy seeds it from the old single-file cache, if that file exists; a per-symbol file wins over it.
`stage` writes <symbol>.json into --out-dir for each symbol in static.json that is new or differs from
the copy in --dir, and prints their names. Only those files need saving, so adding one symbol to the
cache writes about 2 KB, not the whole day's cache.

A symbol whose history request returned no usable opening bars is stored with
"opening_volume_history": [] and "no_history": true, and is never fetched again that day.
"""
import argparse
import json
import pathlib


def merge(directory, legacy=None):
    static = {}
    if legacy and pathlib.Path(legacy).is_file():
        static.update(json.loads(pathlib.Path(legacy).read_text()))
    folder = pathlib.Path(directory)
    if folder.is_dir():
        static.update({path.stem: json.loads(path.read_text()) for path in sorted(folder.glob("*.json"))})
    return static


def stage(static, directory, out_dir):
    saved = merge(directory)
    changed = sorted(symbol for symbol, data in static.items() if saved.get(symbol) != data)
    out = pathlib.Path(out_dir)
    if changed:
        out.mkdir(parents=True, exist_ok=True)
    for symbol in changed:
        (out / f"{symbol}.json").write_text(json.dumps(static[symbol], separators=(",", ":")) + "\n")
    return changed


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    merge_parser = commands.add_parser("merge")
    merge_parser.add_argument("--dir", required=True)
    merge_parser.add_argument("--legacy")
    merge_parser.add_argument("--out", required=True)
    stage_parser = commands.add_parser("stage")
    stage_parser.add_argument("--static", required=True)
    stage_parser.add_argument("--dir", required=True)
    stage_parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    if args.command == "merge":
        static = merge(args.dir, args.legacy)
        pathlib.Path(args.out).write_text(json.dumps(static) + "\n")
        print(f"{len(static)} symbols")
    else:
        changed = stage(json.loads(pathlib.Path(args.static).read_text()), args.dir, args.out_dir)
        print(f"staged {len(changed)}: {' '.join(changed)}")


if __name__ == "__main__":
    main()
