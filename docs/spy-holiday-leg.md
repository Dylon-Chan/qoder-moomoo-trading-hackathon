# Spec: Leg 3, SPY over the Thanksgiving holiday

Status: built 22 Nov 2026, not yet deployed. This is a strategy for a simulated competition, not investment advice.

**Changes from the first draft.** The cycle starts at 15:35, not 15:45. Entries from 17 to 20 Nov filled 5 to 13 minutes after their cycle started, and the 15:50 Watchdog run cancels any entry still working. Leg 2 does not trade that day, so its slot is free. The size sits in `config/limits.json`, which the risk-check skill ships, not in `strategy.json`. The stop is carried to Friday through Wednesday's plan file, not through `hold=` in the order text: Friday's order history does not hold Wednesday's order, and the longer text risked the order note's length limit.

## Summary

Buy SPY at 15:35 on Wednesday 25 Nov, the session before the Thanksgiving market holiday. Hold it through the closed Thursday and sell it at Friday 27 Nov's half-day flatten. One trade, about 25% of equity, with no leverage.

This is the only position the system holds overnight. Every other rule, including the end-of-day flatten for Legs 1 and 2, is unchanged.

## Thesis

Two documented effects point the same way over this window:

- **Pre-holiday returns.** US stocks have earned well above their average daily return on the trading day before a market holiday. See Lakonishok and Smidt (1988) and Ariel (1990).
- **Overnight returns.** Most of the US market's long-run return has come between the close and the next open, not during the session. See Cliff, Cooper and Gulen (2008), and Lou, Polk and Skouras (2019). Legs 1 and 2 flatten every day, so the system never earns this return.

Holding from Wednesday's close to Friday's midday spans the holiday, one overnight gap and Friday's half session.

## Evidence and its limits

- Later studies report the pre-holiday effect weakening after the early 1990s (Vergin and McGinnis, 1999). Treat it as a modest tilt, not a reliable edge.
- This is one trade. It cannot show an edge either way, and the report must say so.
- The position cannot be stopped over the holiday. Thursday is closed, so a gap goes straight to Friday's open. The sizing below is what bounds that loss, not the stop.

## Rules

| # | Rule | Value | Why |
|---|---|---|---|
| 1 | Instrument | `US.SPY` | Most liquid ETF. Its market cap is not checked, as for Leg 2 |
| 2 | Entry day | The session before a date in `calendar.json` `closed` | Derived from the calendar, not hard-coded. This year that is 25 Nov |
| 3 | Entry window | 15:35 to 15:50 ET | After Leg 2's 15:30 to 15:40 window, before the 15:50 flatten. Leg 2 does not trade that day |
| 4 | Direction | Long only | Both effects are long-side |
| 5 | Size | 25% of equity in notional | See "Sizing" |
| 6 | Pre-conditions | Kill switch off, daily loss stop not hit, no SPY position open | The existing risk gate checks |
| 7 | Exposure at the close | Gross exposure after the 15:50 flatten at most 100% of equity | No margin borrowing overnight, so no financing interest |
| 8 | Hold | Exempt from the entry day's 15:50 flatten | The only exemption |
| 9 | Stop | 1.5% below the entry price, checked from Friday's open | Caps Friday's loss once the market trades |
| 10 | Exit | Friday's half-day flatten at 12:50 ET, or the stop | Uses the existing flatten |
| 11 | Overrides | The daily loss stop and the kill switch close it like any position | No exemption from account-level halts |
| 12 | Leg 2 on the entry day | Skip | Avoids two SPY trades on the same afternoon |

**Invalidation.** The trade is wrong if SPY falls 1.5% from entry once Friday trades. The leg is a single, pre-registered trade. It is not repeated or re-entered, so there is no rule to stop trading it.

## Sizing

Size by the worst gap, not by a stop distance. A stop cannot act before Friday's open.

- At 25% of equity, a 4% SPY gap down costs 1% of equity. That is the same as one Leg 1 trade's planned loss.
- A 1.5% stop hit on Friday costs about 0.4% of equity.
- SPY gaps over 4% are rare, but not impossible. A 10% gap would cost 2.5%. That is below the 3% daily loss stop and far below the 10% kill switch.

The notional is also capped by the 40% single-ticker competition limit and by rule 7.

## How it fits the system

| Component | Change |
|---|---|
| `config/strategy.json` | New `spy_holiday` block: `symbol`, `stop_pct` 0.015 |
| `config/limits.json` | Entry window `spy_holiday: ["15:35", "15:50"]`, `spy_holiday_notional_pct` 0.25, `max_overnight_gross_pct` 1.0 |
| `clock.py` (both copies) | `hold_until(calendar, date)`: the next session's date when tomorrow is in `closed`, else None |
| `signal_rules.py` | New leg. Proposes a long when today is the session before a closed date and the time is inside the window. Leg 2 skips on that day |
| `risk_check.py` | Sizes `spy_holiday` by `spy_holiday_notional_pct` instead of the risk budget, capped by `max_overnight_gross_pct`, the position caps and the intraday gross cap. The ticket carries `hold_until` |
| Executor (`execution` skill) | Writes the plan entry with `hold_until` from the ticket and `vwap_exit` false. The order text is unchanged |
| `stop_check.py` | Skips the end-of-day flatten for a position whose plan has `hold_until` later than today. Stops, the daily loss stop and the kill switch still apply |
| Watchdog plan carry-over | **Required.** The Watchdog builds its stop list from today's plan file and today's orders. On Friday neither has the SPY entry, so the position would be closed at the open as having "no stop on file". `stops_from_orders.py --plan-dir $STATE_DIR/plan` now carries any earlier plan entry whose `hold_until` is today or later. Today's plan still wins. If the carry fails, the position is closed at Friday's open, which is the safe failure |
| `schedules.json` | One orchestrator run at 15:35 on 25 Nov: `trader-spy-holiday`, cron `35 15 25 11 *`, cycle type `spy_holiday` |
| Orchestrator prompt | A `spy_holiday` cycle runs strategist, then risk manager, then executor, like `spy_close` |
| Reporter | Reports the leg's P&L on its own line, and says it is one trade |

## Tests to add

- The entry day comes from the calendar: 25 Nov is an entry day, and 24 Nov and 27 Nov are not.
- Outside 15:35 to 15:50 no ticket is approved, and on any other day no proposal is made.
- On the entry day, Leg 2 is skipped.
- Sizing: 25% of equity, capped by the 40% limit and by the overnight gross cap.
- The flatten skips a held position on the entry day and closes it on the exit day.
- The stop, the daily loss stop and the kill switch still close a held position.
- Plan carry-over: on Friday, a plan written on Wednesday with `hold_until` of 27 Nov gives the position its stop.
- Today's plan wins over a carried hold, and without the carry the position is closed at Friday's open.
- The holiday schedule fires on 25 Nov only, at the window's opening time.

## Timeline

- Build and test by Monday 23 Nov.
- Deploy on Tuesday 24 Nov, after the close.
- Before deploying, run `signal_rules.py` and `risk_check.py` locally with `--now 2026-11-25T15:36` on a saved account snapshot. Check the proposal and the ticket size.
- After deploying on Tuesday, start the new schedule once with `deploy.py run trader-spy-holiday`. Tuesday is not an entry day, so the cycle should end with no proposal and place nothing. This checks the strategist's skip path only. The Executor writing `hold_until` and the Watchdog passing `--plan-dir` first run live on Wednesday.
- After deploying, read one Watchdog session's events and confirm its `stops_from_orders.py` command includes `--plan-dir`.
- On Wednesday, watch the 15:35 cycle and the 15:50 and 15:55 Watchdog runs. The SPY position must survive both Watchdog runs.

## Open questions

1. **Is 27 Nov the final competition day?** If so, final results use that day's regular-session close. Holding SPY to the 13:00 close would capture the last 10 minutes and save one order. Selling at 12:50 keeps the existing flatten rule. This spec sells at 12:50 for consistency.
2. **How does the simulator mark SPY before Friday's open?** The Watchdog's first Friday run, at 09:05, sets `day_start_equity`. If SPY is still marked at Wednesday's close then, a gap down counts toward Friday's 3% daily loss stop. That is the intended behaviour, but it should be confirmed.
3. **Should 25% be smaller?** With about four sessions left, a single bad gap matters more to a short Sharpe ratio than its expected gain. 15% halves the gap risk and the expected gain.

## Sources

- Lakonishok, J. and Smidt, S. (1988). Are seasonal anomalies real? A ninety-year perspective. Review of Financial Studies.
- Ariel, R. (1990). High stock returns before holidays: existence and evidence on possible causes. Journal of Finance.
- Vergin, R. and McGinnis, J. (1999). Revisiting the holiday effect: is it on holiday? Applied Financial Economics.
- Cliff, M., Cooper, M. and Gulen, H. (2008). Return differences between trading and non-trading hours: like night and day. Working paper.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: overnight versus intraday expected returns. Journal of Financial Economics.
