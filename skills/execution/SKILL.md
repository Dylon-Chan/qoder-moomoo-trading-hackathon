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
2. For an entry, record the stop first. Read `$STATE_DIR/plan/<date>.json` (or `{}` if it is absent), add the symbol as `{"stop_price": ..., "vwap_exit": true}` (`false` for the `spy_close` and `spy_holiday` legs), plus `"hold_until": <the ticket's hold_until>` when the ticket has one, and write the whole file back with the Write tool, before anything else. The Watchdog closes any position that has no stop on file, so the stop must be published before the order can fill.
3. Call `sim_trade_history_order_list` for today. If an order whose `text` equals the key, or begins with the key followed by a space, exists, adopt its `order_id` and skip to step 6.
4. Call `sim_trade_max_buy_sell` and reduce `qty` if it exceeds what is allowed. For a short entry use `max_sell_short_qty`.
5. Call `sim_trade_input_order` with `acc_id`, `market`, `symbol`, `order_type` 1 (limit), `order_side` (1 buy, 2 sell), `qty`, `price`, `order_trade_time_type` 1. Set `text` to `<key> stop=<stop_price> vwap=<1|0>` for an entry (1 when `vwap_exit` is true, 0 otherwise), or the key alone for a close. The stop in the text is the Watchdog's fallback if the plan file is not visible to it. `hold_until` lives only in the plan file: without it, the Watchdog flattens the position at 15:50 like any other, which is the safe failure.
6. Poll `sim_trade_history_order_list` and find the order by its `order_id` until status is 4, 5, 6 or 7, for at most two minutes. Read `cum_qty` and `avg_fill_price`.
7. If an entry is still unfilled after two minutes, cancel it. Do not chase the price. If nothing filled, remove the symbol from `$STATE_DIR/plan/<date>.json` and write the file back with the Write tool, so a later cycle may try the symbol again.

Order sides: buy to open a long or close a short. Sell to close a long or open a short.

## Result codes

| Code | Action |
|---|---|
| 0 | Store the `order_id`. |
| -5 | The order was not created. For an entry, re-check account and market, then retry once. For a close, follow step 5 of "Closing orders". |
| -11 | Wait for `Retry-After`, repeat step 3, and resubmit only if no order with the key exists. |
| -3, -7, -8, -9 | Do not retry. Log the rejection. |
| timeout or unknown | Do not resend. Repeat step 3 twice, two seconds apart, before any resubmit. |

## Closing orders (Watchdog and end of day)

The close key is `wd-<date>-<symbol>`. It carries no time, so every Watchdog session uses the same key for the same position.

The position decides whether a close is needed, never the order history. For a close, skip step 3 of "Place one order": an earlier close with this key that filled, was cancelled or failed never stops a new close while a position is open. These steps replace it.

1. Call `sim_trade_history_order_list` for today. If an order whose `text` is the close key is still working, another session is closing this position right now. Send nothing and poll it for up to 60 seconds. If it fills and the position is flat, stop without logging an `EXIT`: that session logs it.
2. Cancel every open order for the symbol, and confirm each is cancelled or filled. An earlier close that is still working plus a new one would sell twice.
3. Read the position again. If it is flat, stop. Close only what is still open. The quantity must never exceed the position.
4. Use a limit order priced 0.2% through the last price so it fills, with `text` set to the close key. If an earlier close for this symbol was cancelled unfilled, send a market order (`order_type` 3) instead.
5. If the close returns -5, do not resend. Read the position and today's orders again: the usual cause is that another session's close already took the position. Resend only if the position is still open and no close is working.

## After a fill

- Log `ENTER` or `EXIT` with `qty`, `avg_fill_price`, `order_id`, and for an exit the `pnl` and `risk_usd`.
