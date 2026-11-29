# Strategy

This is a strategy for a simulated competition. It is not investment advice.

## What is traded

Liquid US stocks and SPY, intraday, flat before the close. No options, no leveraged ETFs. The one overnight position is Leg 3, SPY held over the Thanksgiving holiday at 25% of equity with no margin. Margin is used up to 1.6x gross during the session.

The score for return is risk-adjusted, and the leaderboard ranks on return. Leverage scales return and volatility together, so it does not raise a Sharpe ratio, but it does raise the return a working signal earns. From 18 Nov each trade risked 1% of equity, the figure the source paper uses; from 23 Nov it risks 2%, with gross exposure capped at 1.6x, to recover the weekend loss. With about eight daily observations one bad day dominates the ratio, so the design holds nothing overnight except the single Leg 3 trade, sized for its gap, and ends a session at a 3% loss.

**Open selection.** From 20 Nov, once a day, the first entry cycle before 10:30 that ends with no proposal adds up to 12 names to the pre-market list (6 until 23 Nov: on 20 Nov it supplied every tradeable name, and the pool was used up by mid-morning); they are tested from the next cycle. It snapshots the scout's 400-stock universe after 09:45 and ranks each name by dollar turnover since the open over its 5-day average daily turnover, falling back to the snapshot's volume ratio when the screener gives no average. The pre-market list is never replaced, and the list is locked after this one step. Why: the paper selects at the open by opening relative volume, while the scout guesses before it, and the guess missed. On 18 Nov 15 of 20 names and on 19 Nov 17 of 20 opened below 1x relative volume and could not trade. This step is a candidate generator only: the exact relative-volume rule still decides, so it can add names but cannot loosen the filter. It runs after the cycle's entry pass, so it never delays a trade on the pre-market list; its cost is up to 36 kline calls in an otherwise idle cycle.

**Scout ranking.** The watchlist ranks the 400 most liquid stocks by pre-market move times pre-market turnover, which is dollar volume over market cap. Until 18 Nov it weighted by raw dollar volume. That filled the list with mega-caps: on 18 Nov, 15 of 20 names opened below 1x relative volume and could never trade. Re-ranking that day's list by turnover moves four of the five names that did pass (AAOI, AES, TTWO, MDLN) into the top five. That is one day and 20 names, so it shows direction, not size.

## Leg 1: opening-range breakout on stocks in play

**Thesis.** A stock trading unusually heavy volume at the open is being repriced on new information. It tends to keep moving in the direction of its opening range for the rest of the session.

**Rules.** All in `skills/signal-rules/scripts/signal_rules.py`, parameters in `config/strategy.json`.

| # | Rule | Value | Origin |
|---|---|---|---|
| 1 | Universe: opening price | at least $5 | Paper |
| 2 | Universe: 14-day average volume | at least 1,000,000 shares | Paper |
| 3 | Universe: 14-day ATR | above $0.50 | Paper |
| 4 | Universe: market cap | at least $500M | Competition rule |
| 5 | Opening range | first 15 minutes | Paper tests 5, 15, 30, 60. See below |
| 6 | Relative volume | at least 1.0, keep the top 20 | Paper. Was 6 until 20 Nov to save fees, but a round trip costs about $2 against $1,000 of risk. The 8-position and 1.6x gross caps still limit what is held |
| 7 | Direction | long if the opening bar closed up, short if down, none if flat | Paper |
| 8 | Opening gap | skip if above 25% (15% until 23 Nov) | Design choice |
| 9 | Trigger | price beyond the range high or low at a cycle check | Adapted. The paper uses a resting stop order |
| 10 | Confirmation | price above VWAP for longs, below for shorts | Adapted from the SPY paper |
| 11 | No chasing | skip if price is more than one stop distance past the range | Design choice. Widened from half on 18 Nov: with 15-minute polling both breakouts that ran (SHAZ, TJX) were skipped as too extended |
| 12 | Short block | no short if the stock is down 10% on the day | SEC Rule 201 |
| 13 | Stop | 0.5 x ATR from entry | Adapted. The paper uses 0.1 x ATR with a resting stop |
| 14 | Entry window | 09:45 to 14:00 ET | Design choice. Extended from 11:30 on 18 Nov: both trades so far triggered after 10:45, and positions still flatten at 15:50 |
| 15 | Exit | stop, VWAP cross at a half-hour check, or 15:50 ET | Paper holds to the close. VWAP exit from the SPY paper |
| 16 | One trade per symbol per day | a symbol already entered today is skipped and frees its candidate slot | Paper. Added 18 Nov: a held symbol was re-proposed and rejected in every cycle |

**Invalidation.** A position is wrong when it reaches its stop or crosses VWAP against it. The leg is wrong if, after 20 closed trades, expectancy per trade is negative after fees. Stop trading it and say so in the report.

**Why a 15-minute range, not 5 or 30.** The paper's backtest (2016 to 2023, top 20 by relative volume) reports:

| Range | Sharpe | Hit rate | Max drawdown |
|---|---|---|---|
| 5 minutes | 2.81 | 48.4% | 12% |
| 15 minutes | 1.43 | 44.7% | 11% |
| 30 minutes | 0.21 | 42.4% | 35% |
| 60 minutes | 0.40 | 42.3% | 21% |

The 5-minute version needs a resting stop order at entry and a stop 10% of ATR away. Paper trading has neither, and a multi-agent cycle takes minutes. Fifteen minutes is the shortest range the agents can act on reliably.

**Relative volume.** The paper compares today's opening-range volume with the same window over the last 14 sessions. Fetching 14 days of 15-minute bars for every candidate is expensive through an agent, so the script accepts either:

- `opening_volume_history`, which gives the paper's exact ratio; or
- a proxy, opening-range volume as a share of 14-day average daily volume, with a threshold of 6%.

The 6% threshold is a design choice and should be calibrated on day one.

## Leg 2: SPY last half hour

**Thesis.** The S&P 500's last half hour tends to continue the day's move. The published explanation is hedging by option market makers and leveraged ETFs.

**Rules.** At 15:30 ET, compare two returns for SPY, both measured from yesterday's close: to 10:00, and to now. If both are positive, go long. If both are negative, go short. Otherwise do nothing. Stop at 0.3% against the position. Flat at 15:50. No trade on a half day.

This leg is small and close to noise over eight sessions. It is included because it is a clean, published, one-trade-a-day rule that is independent of Leg 1.

## Leg 3: SPY over the Thanksgiving holiday

**Thesis.** US stocks have earned more than an average day on the session before a market holiday, and most of the market's long-run return has come overnight. Legs 1 and 2 flatten every day, so they never earn it.

**Rules.** On the session before a date in the calendar's `closed` list (25 Nov), a 15:35 cycle buys SPY, long only, with an entry window of 15:35 to 15:50. Size is 25% of equity in notional, never more than 100% gross after the flatten, so nothing is borrowed overnight. The position is exempt from that day's 15:50 flatten and closes at the next session's flatten (12:50 on Friday 27 Nov), or earlier at a 1.5% stop checked from Friday's open. The daily loss stop and the kill switch close it like any position. Leg 2 skips that day.

**Sizing.** No stop can act while the market is closed, so the size is set by the gap: a 4% SPY gap down costs 1% of equity, the same as one Leg 1 loss. This is one pre-registered trade. It cannot show an edge either way. Full spec: [spy-holiday-leg.md](spy-holiday-leg.md).

## Evidence and its limits

- **Leg 1.** Zarattini, Barbon and Aziz, "A Profitable Day Trading Strategy for the U.S. Equity Market", Swiss Finance Institute paper 24-98. Without the relative-volume filter the same breakout has a Sharpe of 0.48, so the filter is the edge.
- **VWAP exit.** Zarattini, Aziz and Barbon, "Beat the Market", Swiss Finance Institute paper 24-97. Stops there are checked on a 30-minute grid, which is the precedent for a polling watchdog.
- **Leg 2.** Gao, Han, Li and Zhou, "Market intraday momentum", Journal of Financial Economics 2018. Baltussen, Da, Lammers and Martens, same journal, 2021.

What does not carry over:

- The papers assume a commission of $0.0035 a share. Here each order costs $0.99, about $2 a round trip.
- The papers use resting stop orders and up to 4x leverage. This design has no resting stops and caps gross exposure at 1.6x, 1.4x until 23 Nov.
- These are backtests. A later study reports the SPY effect weakening after 2013.
- Eight sessions cannot confirm any edge. With a true annual Sharpe of 2, the standard error of an eight-day estimate is several times that. The result will be mostly variance.

## Calendar

Sessions: 17, 18, 19, 20, 23, 24, 25 and 27 November 2026. The market is closed on 26 November and closes at 13:00 ET on 27 November. Dates are in `config/calendar.json`, and every agent checks it before acting.

## Sources

- https://ideas.repec.org/p/chf/rpseri/rp2498.html
- https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content
- https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
- https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
- https://academicweb.nd.edu/~zda/intramom.pdf
- https://www.sec.gov/news/press/2010/2010-26.htm
- https://www.nyse.com/markets/hours-calendars
