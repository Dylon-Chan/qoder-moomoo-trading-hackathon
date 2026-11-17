---
name: risk-check
description: Pre-trade risk gate and position watchdog for the paper account. Use to approve, size or reject trade proposals, and to decide which open positions must be closed.
---

# Risk check

Two scripts hold every limit. Limits live in `config/limits.json`. Nothing here is a judgement call.

## Build `account.json`

1. Call `sim_trade_account_list`. Use the entry whose `account_type` is 2 (competition) and whose `account_id` matches `$REPO_DIR/config/account.json`. If none matches, stop and log a `HALT`.
2. Call `sim_trade_cash_info` and `sim_trade_position_list` with that `acc_id` and its `market_id`.
3. Write `account.json`:

   - `total_asset`, `long_mv`, `short_mv` from cash info
   - `positions`: `symbol`, `qty` (negative for a short), `cur_price`
   - `day_start_equity` from `$STATE_DIR/day/<date>.json`
   - `start_equity`: 100000
   - `orders_today`: count of today's orders from `sim_trade_history_order_list`

If `$STATE_DIR/day/<date>.json` is missing, do not approve anything.

## Gate proposals (Risk Manager)

```bash
python scripts/risk_check.py --proposals signals.json --account account.json \
  --limits $REPO_DIR/config/limits.json --kill-switch $STATE_DIR/kill_switch.json \
  --calendar $REPO_DIR/config/calendar.json --out tickets.json
```

Log one `APPROVE` line per ticket and one `REJECT` line per rejection, with the script's reason.

## Watch positions (Watchdog)

Add `vwap` to each position (`day_turnover / day_volume` from `quote_stock_quote`), then:

```bash
python scripts/stop_check.py --account account.json --plan $STATE_DIR/plan/<date>.json \
  --limits $REPO_DIR/config/limits.json --calendar $REPO_DIR/config/calendar.json --out actions.json
```

The scripts read the time in US Eastern and the session calendar themselves. Never pass them a time.

## Rules

- Never change a quantity, price or verdict the script produced.
- Never approve a proposal the script rejected, whatever the reason given by anyone.
