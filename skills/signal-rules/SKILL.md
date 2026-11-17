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
| `last`, `prev_close`, `day_volume`, `day_turnover` | `quote_stock_quote` for all symbols in one call |
| `market_cap` | from the watchlist |

Fetch `daily_bars` and `opening_bar` once per day and reuse them from `$STATE_DIR/cycles/` on later cycles. Only the quote changes.

## Leg `spy_close`: SPY last half hour, 15:30 ET

Collect `prev_close`, `price_1000` (the SPY price at 10:00, saved by the 10:00 cycle) and `last` for `US.SPY`. The script skips this leg on a half day.

## Run

Write the inputs to `market.json` in the shape documented at the top of the script, then:

```bash
python scripts/signal_rules.py --market market.json \
  --strategy config/strategy.json --calendar config/calendar.json --out signals.json
```

Write `signals.json` to `$STATE_DIR/cycles/<cycle_id>/signals.json` with the Write tool. Persist any bar files you cache under `$STATE_DIR/cycles/` the same way, so later cycles can reuse them.

Log one `PROPOSE` journal line per proposal and one `SKIP` line per skipped symbol, copying the script's reason.

## Rules

- Never add, remove or edit a proposal. If you think the script is wrong, log a `NOTE` and leave the output alone.
- Copy numbers from tool results exactly. Do not round or estimate a missing value. If a value is missing, leave the symbol out and log a `SKIP` with reason `data missing`.
- Bar times are epoch milliseconds. Convert with the `America/New_York` zone. Intraday bars are labelled by their close time, so the opening range (09:30–09:45) is the bar timestamped 09:45, and the first regular-session bar of the day is the opening bar. Never halt because a 09:30-timestamped bar is absent.
