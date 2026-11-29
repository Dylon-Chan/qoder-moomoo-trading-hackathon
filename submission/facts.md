# Fact sheet

Every number in the deck, the script and the demo comes from this file. Each figure carries its as-of time.

Sources:

- The trading-evidence dashboard export, synced from the Qoder Memory Store and sessions on 28 Nov 2026.
- `GET /api/v1/forward/schedule_runs` and `/sessions`, read on 28 Nov 2026.
- `docs/` and `config/` in this repo.

## Final result

| Figure | Value |
|---|---|
| Final equity at the 27 Nov regular close | **$95,221.63**. Total assets read from the competition paper account through the Moomoo MCP on 29 Nov, market closed since the 27 Nov close: cash $23,132.67 plus $72,088.96 of positions. The agents recorded nothing after 26 Nov 11:10 ET. |
| Final return | **−4.78%** = 95,221.63 / 100,000 − 1 |
| Still open at the end | DE 56 shares, cost $626.17, last $654.24, +$1,572. INSM 208 shares, cost $170.35, last $170.44, +$18. Neither had a stop on file |
| Last equity the agents recorded | $94,454.27 on 26 Nov 11:10 ET, market closed. −5.55% from start. DE (56 shares at $626.17, +$832 unrealized) and INSM (208 shares at $170.35) were open with no stop on file. |

## Equity by session

| Session | Open | Close | Day | Note |
|---|---|---|---|---|
| 17 Nov | $100,000.00 | $100,345.19 | +0.35% | 1 trade, SHAZ +1.72R |
| 18 Nov | $100,345.19 | $100,251.44 | −0.09% | 2 trades |
| 19 Nov | $100,251.44 | $100,251.44 | 0.00% | No entries. 17 of 20 scouted names opened below 1x relative volume |
| 20 Nov | $100,251.44 | $100,849.22 | +0.60% | Close is the last sample before runs failed at 15:20 ET. Four positions still open |
| 23 Nov | $94,842.65 | $96,520.73 | +1.77% from the open | Opened −5.96% below 20 Nov close after the weekend carry |
| 24 Nov | $96,520.73 | $93,617.03 | −3.01% | Daily loss stop fired at 15:56 ET, after the flatten |
| 25 Nov | $93,617.03 | not recorded | | Runs stopped starting at 13:20 ET |
| 26 Nov | market closed | $94,454.27 at 11:10 ET | | Last snapshot |
| 27 Nov | half day | $95,221.63 | | Every scheduled run failed. Close read from moomoo on 29 Nov |

## Metrics through the 24 Nov close

| Metric | Value |
|---|---|
| Cumulative return | −6.38% |
| Max drawdown, daily closes | 7.17% |
| Max drawdown, intraday | 7.45% |
| Kill switch (−10% from $100,000) | Never reached |
| Annualised Sharpe | −8.3, from 6 daily observations, standard error 6.9. Not meaningful at this sample size |

## Trades through 25 Nov (22 closed, 2 open)

P&L is computed from fill prices in `evidence/trades.csv`. Fees are $0.99 per order, plus $0.000166 per share sold up to $8.30, as in the competition terms. R is net P&L over the planned risk to the stop.

| Metric | All | Leg 1 ORB | Leg 2 SPY close |
|---|---|---|---|
| Closed trades | 22 | 20 | 2 |
| Winners | 5 | 5 | 0 |
| Hit rate | 22.7% | 25% | 0% |
| Average win | $554 | $554 | none |
| Average loss | −$528 | −$583 | −$118 |
| Profit factor | 0.31 | 0.32 | 0 |
| Net P&L | −$6,215 | −$5,979 | −$235 |
| Cumulative R | −10.3R | −7.87R | −2.44R |
| Status | | Invalidated by its own rule: 20 trades, negative expectancy | 18 trades short of a verdict |

Net P&L from fills is −$6,215 through 24 Nov. Equity fell $6,383 from $100,000 to the 24 Nov close. The fills explain all but $168.

The dashboard's per-trade net P&L is wrong for the trades closed on 23 Nov. It spreads the weekend loss over that day's fills as negative fees, so it shows a 45% hit rate and a profit factor of 0.73. Do not quote those. The Reporter agent's own 24 Nov report gave an 18% hit rate, close to the true 22.7%.

The five winners: CLS short on 23 Nov +$1,553 (+0.81R), ASTS short on 23 Nov +$792 (+0.41R), SHAZ long on 17 Nov +$345 (+1.72R), MDLN long on 18 Nov +$61, DELL long on 25 Nov +$17.

Worst trades: NBIS short on 20 Nov −$2,161 (−2.17R) and ADI short on 20 Nov −$1,560 (−1.57R), both carried over the weekend, together −$3,722. INTU long on 20 Nov −$1,034 (VWAP exit), BURL long on 24 Nov −$1,018 (stop, −1.43R), MSTR short on 23 Nov −$663 (VWAP exit).

Losses past the planned risk: NBIS −2.17R, ADI −1.57R, BURL −1.43R, SPY on 24 Nov −1.26R, SPY on 23 Nov −1.18R, INTU −1.16R. Stops are checked by polling, not resting at the broker, so a loss can run past 1R.

## Decision log

- 4,706 structured journal lines from 17 to 26 Nov, one per decision, rejections included.
- By action: 3,719 SKIP, 689 NOTE, 120 SCOUT, 49 HALT, 39 APPROVE, 33 PROPOSE, 24 ENTER, 24 EXIT, 7 REJECT, 2 CANCEL.
- By agent: Strategist 2,646, Analyst 1,284, Watchdog 549, Orchestrator 147, Executor 44, Risk Manager 29, Reporter 7.
- Top skip reasons: relative volume below the threshold 1,757; outside the top by pre-market activity 896; no breakout yet 387; pre-market dollar volume too low 364; already entered today 230; opening gap too large 107; short blocked, stock down 10% on the day 23.

## Agent runs and credits

- 900 scheduled runs from 17 to 27 Nov: 665 completed, 235 failed.
- Failed runs by day: 18 Nov 2, 20 Nov 12 (09:00, 11:00, then every run from 15:20 to 16:20 ET), 24 Nov 6, 25 Nov 37 (every run from 13:20 ET), 26 Nov 71, 27 Nov 107 (all).
- 214 of the 215 failures from 25 Nov 13:20 ET onward share one error: `session_creation_failed`, "cloud-agents-service rejected a request containing credentials" (HTTP 409). The other was "Qoder error 112". The same 409 also caused failures on 20 and 24 Nov. The session never started, so no agent could log it. On 28 Nov a manual `POST /sessions` got the same message with `"type": "billing_error"`, so the likely cause is the Qoder account running out of credits. The agents used 6,523 credits through 26 Nov.
- Credits through 26 Nov: 6,522.8 in total. Watchdog 3,292.6 (50%), Orchestrator 1,523.5, Strategist 705.5, Executor 260.6, Analyst 225.9, Risk Manager 183.5, Reporter 59.2. That is 294 credits per closed trade.

## Timeline of failures and fixes

| Date | What happened | What changed |
|---|---|---|
| 18 Nov | Scout ranked by raw dollar volume. 15 of 20 names were mega-caps that opened below 1x relative volume. Three scout halts cost every cycle before 10:30. Two Watchdog schedules both fired at 15:50 and sent two closes for one position | Ranked by pre-market turnover. Orchestrator copies the last watchlist if the scout fails. Close key `wd-<date>-<symbol>`, and a test forbids two Watchdog runs inside one timeout |
| 18 Nov | Both breakouts that ran (SHAZ, TJX) were skipped as too extended under 15-minute polling | Chase limit widened from half to one stop distance. Entry window extended from 11:30 to 14:00 |
| 19 Nov | 17 of 20 scouted names opened below 1x relative volume. No trades | Open selection from 20 Nov: after 09:45, add up to 6 (later 12) names ranked by turnover since the open |
| 20 Nov | Every run from 15:20 to 16:20 ET failed. No 15:50 flatten. ADI, NBIS, ROST and PDD were carried over the weekend. ADI and NBIS shorts gapped up | The Watchdog's orphan rule closed all four at 09:33 on 23 Nov. Loss on the four: $3,844, of which ADI and NBIS $3,722 |
| 23 Nov | Equity opened at $94,843 | Risk per trade raised from 1% to 2% and gross cap from 1.4x to 1.6x to try to recover. This doubled risk after a loss. These two config changes ran live but are not committed |
| 24 Nov | Seven trades, all losers. Day −3.01% | Daily loss stop fired at 15:56 ET, after the 15:50 flatten, so the book was already flat and it halted nothing |
| 25 Nov | ORB reached 20 closed trades at −7.87R, which fires its invalidation rule. From 13:20 ET every run failed to start, so no 15:50 flatten and no SPY holiday leg | DE and INSM were held over Thanksgiving unmanaged |
| 26 to 27 Nov | Only the 26 Nov morning runs started. Nothing ran on 27 Nov | Final settlement used whatever DE and INSM were worth at the 27 Nov close |

## System facts

- 7 Qoder Cloud Agents on Forward templates: Orchestrator with a multi-agent roster of Analyst, Strategist, Risk Manager and Executor, plus an independent Watchdog and Reporter.
- 15 cron schedules in America/New_York. Watchdog every 5 minutes from 09:00 to 15:55 ET.
- 5 versioned skills (scout, signal-rules, risk-check, execution, journal) whose Python scripts hold every rule. The model gathers inputs, runs the script and records the result.
- State in one Qoder Memory Store, `trader-state`, mounted on all seven templates.
- Each template allows only its own Moomoo tools. Live-account tools are denied everywhere, and `build_templates.py` refuses to build a template that allows one.
- Moomoo MCP through a Forward Mode vault with OAuth, market data scope.
- Tests: `tests/test_rules.py` passes, 28 Nov.
- Dashboard: separate repo `trading-hackathon-dashboard`, React and Vite, read-only, GET requests only, token kept server-side, deployed to Qoder Sites, "Made with Qoder".
