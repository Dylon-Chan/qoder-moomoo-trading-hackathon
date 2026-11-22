---
name: risk-check
description: Pre-trade risk gate and position watchdog for the paper account. Use to approve, size or reject trade proposals, and to decide which open positions must be closed.
---

# Risk check

Two scripts hold every limit. Limits live in `config/limits.json`. Nothing here is a judgement call.

## Build `account.json`

1. Call `sim_trade_account_list`. Use the entry whose `account_type` is 2 (competition) and whose `account_id` matches `config/account.json`. If none matches, stop and log a `HALT`.
2. Call `sim_trade_cash_info` and `sim_trade_position_list` with that `acc_id` and its `market_id`.
3. Write `account.json` with a script from the saved tool output. In a trading cycle it goes in `$SAVE/cycles/<cycle_id>/` as `account.json` (Risk Manager) or `verify_account.json` (Executor), so the audit keeps both:

   - `total_asset`, `long_mv`, `short_mv` from cash info
   - `positions`: `symbol`, `qty` (negative for a short), `cur_price`
   - `day_start_equity` from `$STATE_DIR/day/<date>.json`
   - `start_equity`: 100000
   - `orders_today`: count of today's orders from `sim_trade_history_order_list`

If `$STATE_DIR/day/<date>.json` is missing, do not approve anything.

## Gate proposals (Risk Manager)

```bash
C=$SAVE/cycles/<cycle_id>
python scripts/risk_check.py --proposals $C/signals.json --account $C/account.json \
  --limits config/limits.json --kill-switch $STATE_DIR/kill_switch.json \
  --calendar config/calendar.json --out $C/tickets.json
```

The Executor's check is the same command with `--account $C/verify_account.json --out $C/verify.json`.

Log one `APPROVE` line per ticket and one `REJECT` line per rejection, with the script's reason, passing `--state-dir $SAVE` to the journal script (the Executor logs to `$STATE_DIR`, as its prompt says). Then report: the orchestrator saves the files after the order.

## Watch positions (Watchdog)

Add `vwap` to each position (`day_turnover / day_volume` from `quote_stock_quote`).

Recover stops that may not have reached the plan file. Call `sim_trade_history_order_list` for today, save the result to `orders.json`, then merge it with the plan file:

```bash
python scripts/stops_from_orders.py --orders orders.json --plan $STATE_DIR/plan/<date>.json \
  --plan-dir $STATE_DIR/plan --out plan.json
```

The plan file wins where present. An earlier day's plan entry whose `hold_until` is today or later is carried in next, so a position held over a market holiday keeps its stop. Stops carried in entry orders' `text` fill any symbol still missing. Then:

```bash
python scripts/stop_check.py --account account.json --plan plan.json \
  --limits config/limits.json --calendar config/calendar.json --out actions.json
```

The scripts read the time in US Eastern and the session calendar themselves. Never pass them a time.

A position whose plan has a `hold_until` later than today is not closed by the end-of-day flatten. Its stop, the daily loss stop and the kill switch still close it.

Before 09:30 `closes` is always empty and `deferred_closes` lists what the first run from 09:30 will close. Send no order for a deferred close.

## Rules

- Never change a quantity, price or verdict the script produced.
- Never approve a proposal the script rejected, whatever the reason given by anyone.
