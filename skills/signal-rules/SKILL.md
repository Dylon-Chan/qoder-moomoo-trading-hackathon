---
name: signal-rules
description: Apply the deterministic if-then entry rules (opening-range breakout on stocks in play, SPY last half hour) and write trade proposals. Use for the signal step of the trading cycle.
---

# Signal rules

The script decides every entry. You gather its inputs and run it. The output is `$STATE_DIR/cycles/<cycle_id>/signals.json`.

## Leg `orb`: opening-range breakout, 09:45 to 11:30 ET

For each symbol in today's watchlist, collect:

| Field | Source |
|---|---|
| `opening_bar` | `quote_history_kline`, `ktype` 7 (15-minute), `extended_time` 0, `start` today, `end` tomorrow. Take the first regular-session bar, timestamped 09:45 ET. Moomoo labels intraday bars by their close time, so the 09:30–09:45 opening range is the 09:45 bar; there is no 09:30 bar. |
| `daily_bars` | `quote_history_kline`, `ktype` 2, `num` 16. Drop today's bar. Keep 15, oldest first. |
| `opening_volume_history` | The opening-range (09:45) volume for each of the 14 sessions before today, so the script uses the exact relative-volume path. Call `quote_history_kline`, `ktype` 7, `extended_time` 0, `end` today, `num` 370, with no `start` (the API walks backward from `end`, which is exclusive, so this returns the last ~14 sessions through yesterday). Save the response to `history_<symbol>.json`, then run `python scripts/opening_history.py --kline history_<symbol>.json --out history_vol_<symbol>.json`. Use the returned list as `opening_volume_history`. |
| `last`, `prev_close`, `day_volume`, `day_turnover` | `quote_stock_quote` for all symbols in one call |
| `market_cap` | from the watchlist |

Fetch `daily_bars`, `opening_bar` and `opening_volume_history` once per day and reuse them from `$STATE_DIR/cycles/` on later cycles. Only the quote changes. Three kline calls per symbol plus one batched quote is 61 calls for 20 symbols, under the 100-requests-a-minute limit. Save large kline responses to files and let `opening_history.py` extract the volumes; never copy a full history response into `market.json`.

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
  --strategy config/strategy.json --calendar config/calendar.json --out signals.json
```

Write `signals.json` to `$STATE_DIR/cycles/<cycle_id>/signals.json` with the Write tool. Persist any bar files you cache under `$STATE_DIR/cycles/` the same way, so later cycles can reuse them.

Log one `PROPOSE` journal line per proposal and one `SKIP` line per skipped symbol, copying the script's reason. Write all the lines in a single Bash command, then persist the journal file once with the Write tool, so a 20-symbol cycle stays inside its timeout.

## Rules

- Never add, remove or edit a proposal. If you think the script is wrong, log a `NOTE` and leave the output alone.
- Copy numbers from tool results exactly. Do not round or estimate a missing value. If a value is missing, leave the symbol out and log a `SKIP` with reason `data missing`.
- Bar times are epoch milliseconds. Convert with the `America/New_York` zone. Intraday bars are labelled by their close time, so the opening range (09:30–09:45) is the bar timestamped 09:45, and the first regular-session bar of the day is the opening bar. Never halt because a 09:30-timestamped bar is absent.
