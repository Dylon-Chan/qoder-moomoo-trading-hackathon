---
name: signal-rules
description: Apply the deterministic if-then entry rules (opening-range breakout on stocks in play, SPY last half hour) and write trade proposals. Use for the signal step of the trading cycle.
---

# Signal rules

The script decides every entry. You gather its inputs and run it. The output is `$STATE_DIR/cycles/<cycle_id>/signals.json`.

## Leg `orb`: opening-range breakout, 09:45 to 14:00 ET

Today's symbols are the `candidates` in `$STATE_DIR/watchlist/<date>.json` plus the `added` list in `$STATE_DIR/watchlist/<date>.open.json` if that file exists. Take `market_cap` from whichever file lists the symbol.

### Open selection (once a day, after the entry pass)

The pre-market list guesses which stocks will be busy. After the open you can see it, so one cycle a day adds the busiest few the scout missed. It runs after the normal entry pass, so it never delays a trade on today's list. Do it only when all of these hold:

- `$STATE_DIR/watchlist/<date>.open.json` does not exist,
- the cycle time is before 10:30,
- this cycle's `signals.json` is written, journaled and persisted, and it has **no proposals**. With a proposal, report straight away: the risk gate and the executor are waiting. A later cycle selects.

Once the file exists the day's list is locked: never select again.

1. Read `$STATE_DIR/watchlist/<date>.universe.json`. It holds numbers only. If it is missing, skip to step 3 with no snapshot file.
2. Call `quote_market_snapshot` for every symbol in it, in one call, or two halves if the call is refused for size. Build `open_snapshots.json` with a script from the saved output, one row per symbol: `symbol`, `last` (last price), `open` (today's open), `prev_close`, `turnover` (today's dollar turnover), and `volume_ratio` if the row carries it.
3. Run the selection script. Leave out `--snapshots` if step 1 or 2 failed; the script then adds nothing.

   ```bash
   python scripts/select_open.py --universe $STATE_DIR/watchlist/<date>.universe.json \
     --watchlist $STATE_DIR/watchlist/<date>.json --snapshots open_snapshots.json \
     --strategy config/strategy.json --cycle-id <cycle_id> --out open.json
   ```

4. Write `open.json` unchanged to `$STATE_DIR/watchlist/<date>.open.json` with the Write tool straight away. Writing it locks the day's list, also when it adds nothing.
5. Log one `NOTE` with reason `open selection` and data `{"added": [symbols], "method": ..., "scored": ...}`, and persist the journal file again.
6. For the added symbols, fetch `daily_bars`, `opening_volume_history` and `opening_bar` as the table below says, add them to the static file and write it back once. Then report. They are tested from the next cycle on, by the same rules as every other name.

For each of today's symbols, collect:

| Field | Source |
|---|---|
| `opening_bar` | `quote_history_kline`, `ktype` 7 (15-minute), `extended_time` 0, `start` today, `end` tomorrow. Take the first regular-session bar, timestamped 09:45 ET. Moomoo labels intraday bars by their close time, so the 09:30–09:45 opening range is the 09:45 bar; there is no 09:30 bar. |
| `daily_bars` | `quote_history_kline`, `ktype` 2, `num` 16. Drop today's bar if there is one (before the open there is none). Keep the 15 most recent completed sessions, oldest first. |
| `opening_volume_history` | The opening-range (09:45) volume for each of the 14 sessions before today, so the script uses the exact relative-volume path. Call `quote_history_kline`, `ktype` 7, `extended_time` 0, `end` today, `num` 370, with no `start` (the API walks backward from `end`, which is exclusive, so this returns the last ~14 sessions through yesterday). Save the response to `history_<symbol>.json`, then run `python scripts/opening_history.py --kline history_<symbol>.json --out history_vol_<symbol>.json`. Use the returned list as `opening_volume_history`. |
| `last`, `prev_close`, `day_volume`, `day_turnover`, `quote_time` | `quote_stock_quote` for all symbols in one call. `quote_time` is the quote's update time in epoch milliseconds, as returned. |
| `market_cap` | from the watchlist |

`daily_bars`, `opening_bar` and `opening_volume_history` do not change during the day. Keep them in one file, `$STATE_DIR/cycles/<date>.static.json`, shaped `{"US.NVDA": {"opening_bar": ..., "daily_bars": [...], "opening_volume_history": [...]}}`. The 09:30 prepare run stores `daily_bars` and `opening_volume_history` before the open, so the first entry cycle normally needs one kline call per symbol, for `opening_bar`. At the start of a cycle read that file. For each watchlist symbol fetch only the inputs it lacks, whichever they are, add them, and write the whole file back once with the Write tool. If the file is absent, fetch all three for every symbol: that is the old slow path, not a reason to stop. When every symbol is complete, make no kline call at all: the only call in the cycle is the batched quote. Three kline calls per symbol plus one batched quote is 61 calls for 20 symbols, under the 100-requests-a-minute limit. If a call is rate-limited, wait for the retry window and carry on. Save large kline responses to files and let `opening_history.py` extract the volumes; never copy a full history response into `market.json`.

## Prepare the static file (09:30 ET, before the open)

Do this only when asked to prepare. It moves the slow history calls out of the first entry cycle, where they cost eight minutes on 18 Nov.

1. Read today's watchlist and the static file, if it exists.
2. For each watchlist symbol that lacks them, fetch `daily_bars` and `opening_volume_history` exactly as the table above says. Both describe completed sessions, so they are final before the open. Do not fetch `opening_bar`: it does not exist until 09:45.
3. Write `$STATE_DIR/cycles/<date>.static.json` once with the Write tool, shaped `{"US.NVDA": {"daily_bars": [...], "opening_volume_history": [...]}}`. Keep any symbols and fields already in it.
4. Log one `NOTE` with the number of symbols stored and the number missing, and persist the journal file.

Build no `market.json`, run no signal script and write no `signals.json` in this run. If one symbol fails, leave it out: the entry cycle fetches what is missing.

## Leg `spy_close`: SPY last half hour, 15:30 ET

Collect for `US.SPY`:

| Field | Source |
|---|---|
| `prev_close`, `last` | `quote_stock_quote` |
| `price_1000` | `quote_history_kline`, `ktype` 7 (15-minute), `extended_time` 0, `start` today, `end` tomorrow. Save the response to `spy_today.json`, then run `python scripts/bar_close.py --kline spy_today.json --date <date> --time 10:00 --out spy_1000.json` and copy its `price_1000`. This is the close of the bar timestamped 10:00 ET. |

No earlier cycle saves `price_1000`; always read it from today's bars. If `bar_close.py` fails, log a `HALT`. The script skips this leg on a half day.

## Run

Write the inputs to `market.json` in the shape documented at the top of the script, then:

```bash
python scripts/signal_rules.py --market market.json \
  --strategy config/strategy.json --calendar config/calendar.json \
  --entered $STATE_DIR/plan/<date>.json --out signals.json
```

Speed decides whether a breakout is still tradable, so do the steps in this order and nothing extra:

1. Build `market.json` and run the script with Bash. `market.json` is scratch: never persist it with the Write tool, and never persist quotes or bar files.
2. Write `signals.json` to `$STATE_DIR/cycles/<cycle_id>/signals.json` with the Write tool. It is small.
3. Log the journal lines and persist this run's journal file once.
4. Only if you fetched kline data this cycle, write the static file back. Do this last. The static file is the only cache you persist. Never persist `history_<symbol>.json`, `history_vol_<symbol>.json` or any other per-symbol file: they are scratch, and writing them costs the cycle minutes.

Log the script's output with one command. It writes one `PROPOSE` line per proposal and one `SKIP` line per skip, each carrying the numbers the rule compared (price, breakout level, VWAP, relative volume and threshold), so every skip can be checked later:

```bash
# from the journal skill's folder
python scripts/journal.py signals --state-dir $STATE_DIR --agent trader-strategist \
  --signals <full path to this cycle's signals.json> --part <HHMM>
```

Never write `PROPOSE` or `SKIP` lines by hand.

## Rules

- Never add, remove or edit a proposal. If you think the script is wrong, log a `NOTE` and leave the output alone.
- Copy numbers from tool results exactly. Do not round or estimate a missing value. If a value is missing, leave the symbol out and log a `SKIP` with reason `data missing`.
- Bar times are epoch milliseconds. Convert with the `America/New_York` zone. Intraday bars are labelled by their close time, so the opening range (09:30–09:45) is the bar timestamped 09:45, and the first regular-session bar of the day is the opening bar. Never halt because a 09:30-timestamped bar is absent.
