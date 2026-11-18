---
name: execution
description: Place, track and close orders in the Moomoo competition paper account safely and without duplicates. Use whenever an order is placed, cancelled or closed.
---

# Execution

Paper trading has market and limit orders only, and order placement is not idempotent. Follow this procedure for every order.

## Before any order

1. Call `sim_trade_account_list`. Find the entry with `account_type` 2 whose `account_id` equals the one in `config/account.json`. Use its `account_id` as `acc_id` and its `market_id` as `market`. If it does not match, stop and log a `HALT`.
2. Use only `sim_trade_*` tools. Never call a tool whose name starts with `trading_`, `account_` or `crypto_`. Those reach live accounts.
3. The symbol must start with `US.`.

## Place one order

1. Take the idempotency key: the ticket's `key` for an entry, or the key your prompt gives for a close.
2. For an entry, record the stop first. Read `$STATE_DIR/plan/<date>.json` (or `{}` if it is absent), add the symbol as `{"stop_price": ..., "vwap_exit": true}` (`false` for the `spy_close` leg), and write the whole file back with the Write tool, before anything else. The Watchdog closes any position that has no stop on file, so the stop must be published before the order can fill.
3. Call `sim_trade_history_order_list` for today. If an order whose `text` equals the key, or begins with the key followed by a space, exists, adopt its `order_id` and skip to step 6.
4. Call `sim_trade_max_buy_sell` and reduce `qty` if it exceeds what is allowed. For a short entry use `max_sell_short_qty`.
5. Call `sim_trade_input_order` with `acc_id`, `market`, `symbol`, `order_type` 1 (limit), `order_side` (1 buy, 2 sell), `qty`, `price`, `order_trade_time_type` 1. Set `text` to `<key> stop=<stop_price> vwap=<1|0>` for an entry (1 when `vwap_exit` is true, 0 otherwise), or the key alone for a close. The stop in the text is the Watchdog's fallback if the plan file is not visible to it.
6. Poll `sim_trade_history_order_list` and find the order by its `order_id` until status is 4, 5, 6 or 7, for at most two minutes. Read `cum_qty` and `avg_fill_price`.
7. If an entry is still unfilled after two minutes, cancel it. Do not chase the price.

Order sides: buy to open a long or close a short. Sell to close a long or open a short.

## Result codes

| Code | Action |
|---|---|
| 0 | Store the `order_id`. |
| -5 | The order was not created. Re-check account and market, then retry once. |
| -11 | Wait for `Retry-After`, repeat step 3, and resubmit only if no order with the key exists. |
| -3, -7, -8, -9 | Do not retry. Log the rejection. |
| timeout or unknown | Do not resend. Repeat step 3 twice, two seconds apart, before any resubmit. |

## Closing orders (Watchdog and end of day)

1. Cancel every open order for the symbol first, and confirm each is cancelled or filled. An earlier close that is still working plus a new one would sell twice.
2. Read the position again. Close only what is still open. The quantity must never exceed the position.
3. Use a limit order priced 0.2% through the last price so it fills. If an earlier close for this symbol went unfilled, send a market order (`order_type` 3) instead.

## After a fill

- Log `ENTER` or `EXIT` with `qty`, `avg_fill_price`, `order_id`, and for an exit the `pnl` and `risk_usd`.
