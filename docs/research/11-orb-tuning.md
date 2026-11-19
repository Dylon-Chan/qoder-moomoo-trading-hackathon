ISSUES

Status reason: I got the full paper and read it end to end, but it reports far fewer sensitivities than the brief assumes. Top-N, stop size (stocks paper), long vs short, price buckets, gap size, results by year and earnings/news splits are NOT in the paper. Where I give numbers they are labelled. Everything about live-system differences is inference from the paper plus arithmetic.

I also read the live code read-only (/Users/cdg0001108/Documents/ws/qoder-moomoo-trading-hackathon: config/strategy.json, config/limits.json, skills/signal-rules/scripts/signal_rules.py, skills/risk-check/scripts/risk_check.py, skills/execution/SKILL.md) to settle how entries and stops are built. Facts from that code: (1) the stop is anchored to the current price at the poll (`stop = last -/+ 0.5 x ATR`), not to the range edge; (2) the entry is a limit order 0.1% through `last` (limits.json entry_slippage_pct 0.001), cancelled if unfilled after two minutes, not a plain market order; (3) the only guard on lateness is `max_chase_stop_fraction` 1.0, i.e. skip if the price is more than 0.5 ATR past the range edge; (4) entry window 09:45 to 14:00 in limits.json; (5) gross cap 1.4x and position cap 38% means at most three full-size positions, so the "top 6" is in practice "the first three or four that trigger".

Challenge to round 1: 08-skeptic.md section 8 calls the paper "a 44% hit-rate strategy". The 48.4% and 44.7% in Tables 2 and 3 are portfolio-level hit ratios (INFERRED: the S&P 500 row shows 54.9%, which is the share of up days). The per-trade win rate is much lower, about 15 to 24%, and the QQQ paper's own per-trade win rate is 24%. This matters for what an average winner looks like.

Labels: SOURCED = I opened the page/PDF and the number is there. CHART = read off a figure by eye, about +/-0.02R. SECONDHAND = search summary only. INFERRED = my arithmetic or reasoning. GUESS = no evidence.

## 0. Sources opened

- Paper, full text, 26 pages (SFI Research Paper 24-98 / SSRN 4729284), Concretum copy: https://concretumgroup.com/wp-content/uploads/2026/02/A-Profitable-Day-Trading-Strategy-For-The-U.S.-Equity-Market.pdf . A second copy on alexandria.unisg.ch (bitstream 3c2989c4-688d-4d78-8a71-f02690990d51) has identical text, only the address and email differ. SSRN direct PDF returned 403, the SFI URL did not resolve. Page numbers below are the paper's own page numbers.
- Zarattini and Aziz, "Can Day Trading Really Be Profitable?" (SSRN 4416622), QQQ/TQQQ: https://concretumgroup.com/wp-content/uploads/2026/02/Can-Day-Trading-Really-Be-Profitable.pdf
- Zarattini and Aziz, VWAP "Holy Grail" (SSRN 4631351): https://concretumgroup.com/wp-content/uploads/2026/02/Volume-Weighted-Average-Price.pdf
- Replications and critiques: QuantConnect research post and forum thread (https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/ , https://www.quantconnect.com/forum/discussion/18444/opening-range-breakout-for-stocks-in-play/), Tradoki (https://blog.tradoki.com/posts/opening-range-breakout-stocks-in-play-research), danfin.net (https://danfin.net/opening-range-breakout-research), mql5 five-index replication of the QQQ paper (https://www.mql5.com/en/blogs/post/776235), giovannibrusco QQQ replication (https://github.com/giovannibrusco/zarattini-2023-orb-qqq), GitHub PR #12 POB-CL-DT (https://github.com/patrickobirmingham-eng/POB-CL-DT/pull/12), CXO Advisory (https://www.cxoadvisory.com/individual-investing/intraday-trading-of-overactive-stocks-via-opening-range-breakout/), Moomoo simulated-order API page (https://open.moomoo.com/api/sim-trade/input-order).
- Not found: any follow-up paper by the same authors extending the stocks-in-play paper, and any independent full-sample replication of the stocks-in-play paper with published numbers outside 2016. The 2026 "Fast Alphas" Concretum note (Zarattini and Pagani) is not about ORB.

## 1. The paper's exact rules (SOURCED, paper pp. 6-10, 14-17)

| Item | Paper | Where |
|---|---|---|
| Universe | All US-listed stocks 2016-2023, about 7,000 incl. delisted (CRSP), IQFeed intraday data, unadjusted for splits and dividends | p.7-8 |
| Filters | Open price above $5; 14-day average volume at least 1,000,000; 14-day ATR above $0.50 | p.9 |
| Relative volume | Volume in the first 5 minutes today divided by the mean of the same first-5-minute volume over the previous 14 days. Computed at 09:35. The 15m/30m/60m variants use the first 15/30/60 minutes against the same window | p.14, p.19 |
| Selection | Relative volume at least 100% (1.0x), then top 20 by relative volume | p.15 |
| Direction | Colour of the opening 5-minute candle. Doji gets no trade | p.6, 9 |
| Entry | Buy-stop at the 5-minute high (sell-stop at the low), resting from 09:35 to the close. Fills at the stop price. No slippage modelled. Example: BLDR sell-stop at 174.44 triggered about 10:00 | p.9, Fig 2 |
| Stop loss | 10% of the 14-day ATR from the entry price | p.9, 16 |
| Exit | Stop, or market close 16:00. No profit target | p.9 |
| Sizing | Risk 1% of capital to the stop. Leverage cap 4x. The paper does not say whether the 4x is per position or on the book. The QuantConnect and PR #12 versions apply it per slot of 1/20 of equity | p.10, 16 |
| Costs | $0.0035 per share commission (IBKR tiered). Nothing for spread, slippage, borrow, locates | p.10 |
| Start capital | $25,000 | p.10 |

Note for the live system: the paper's stop is 10% of ATR, NOT 50%. The live system uses 0.5 ATR, five times wider. CONTEXT.md lists this as "instead of the paper's" without stating the paper's number. It is 0.1 ATR.

## 2. Every sensitivity the paper reports

### 2a. Relative volume (Figure 4, p.14; text p.14-15)
Average net PnL per trade in R for the 5-minute ORB, base filters, grouped by cumulative threshold (each bar is "relative volume above X%", not a decile; it is cumulative, so bars overlap).
- SOURCED in text: below 100%: -0.02R. Above 100%: +0.08R. Above 3,000%: +0.38R.
- CHART reads of the bars: above 200% about 0.10R; above 500% about 0.115R; above 700% about 0.13R; above 1,000% about 0.16R; above 1,500% about 0.19R; above 2,000% about 0.27R; above 2,100% about 0.31R; above 2,200% about 0.35R, then a plateau of 0.31 to 0.37R out to 3,000%.
- Shape: flat at 0.10 to 0.115R between 2x and 6x, climbs from 7x, and steps up between 17x and 22x. Monotone with one small dip.
- Caveat on the reading: the paper does not say whether a bar labelled ">200%" is everything above 2x (cumulative) or only the 200 to 300% bin. The text gives "-0.02R below 100%" and "0.08R above 100%", and the left-to-right monotone shape reads as cumulative thresholds, but that is an assumption.
- INFERRED, cumulative reading: the 1x to 2x slice on its own is weak. If the above-1x mean is 0.08R and the above-2x mean is 0.105R, a 1x to 2x bucket holding 40 to 60% of trades has a mean of roughly 0.03 to 0.06R before any slippage. INFERRED, bin reading: the 100 to 200% bin earns about 0.08R and the 200 to 300% bin about 0.105R, so the case for a 2x floor is weaker (0.08 vs 0.105). Either way the gradient from 1x to 2x to 10x is positive; only its steepness is uncertain. SHAZ (1.8x on day 1) is the only trade so far in the 1x to 2x zone; TTWO (3.1x) and MDLN (20x) are not.
- No deciles, no Sharpe by bucket, no trade counts per bucket. The paper says only a "limited number" of stocks reach 30x (p.15).
- With versus without the filter (Table 2, p.17): base ORB 29% total, 3.2% a year, Sharpe 0.48, hit ratio 41.4%, max drawdown 13%, alpha 3.3%. With relative volume and top 20: 1,637% total, 41.6% a year, volatility 14.8%, Sharpe 2.81, hit ratio 48.4%, max drawdown 12%, worst day -1.61%, alpha 35.8%, beta 0.00. S&P 500: 198%, 14.2% a year, Sharpe 0.78. Hit ratio here is the daily portfolio hit ratio, not the per-trade win rate (INFERRED from the 54.9% S&P 500 row).

### 2b. Opening-range length (Table 3, p.19; Fig 6, p.18), all with relative volume at least 1x in the matching window, top 20, stop 10% ATR
| Range | Total | IRR | Vol | Sharpe | Hit | MDD | Alpha |
|---|---|---|---|---|---|---|---|
| 5 min | 1,637% | 41.6% | 14.8% | 2.81 | 48.4% | 12% | 35.8% |
| 15 min | 272% | 17.4% | 12.2% | 1.43 | 44.7% | 11% | 16.9% |
| 30 min | 21% | 2.3% | 11.1% | 0.21 | 42.4% | 35% | 2.8% |
| 60 min | 39% | 4.1% | 10.2% | 0.40 | 42.3% | 21% | 4.4% |
| Equal-weight combo | 234% | 15.8% | 7.9% | 1.99 | 47.3% | 7% | 15.0% |
The authors say the reason 5 minutes wins "is unclear" (p.19). CHART (Fig 6): the 15-minute curve tracks the S&P 500 and flattens after mid-2022; 30-minute is flat to negative until 2023.

Take-away: the live 15-minute range is the version that earns about 42% of the 5-minute return (17.4 vs 41.6 IRR) and about 51% of its Sharpe (1.43 vs 2.81). It is still positive.

### 2c. Per-stock results (Tables 4 and 5, pp.20-21)
25 best and 25 worst tickers by cumulative R for each range, selected after the fact. Win ratios of the best: 17 to 24% (5m), 18 to 27% (15m). Worst: 9 to 15% (5m). Example DDD: +385R on a 21% win ratio. So the payoff is a low win rate with a fat right tail, at a 10% ATR stop. Typical per-trade win rate is about 15 to 20% (INFERRED from these tables; QuantConnect commenters cite about 17%, SECONDHAND).

### 2d. Not reported in the paper (looked, not found)
Top-N sensitivity (only N=20). Stop size for stocks (only 10%). Long vs short split. Price buckets. Gap size. Results by calendar year (only equity-curve figures, Figs 3, 5, 6). Earnings or news split (the paper says news and earnings analysis is future work, p.22-23). Time-of-day of entry. Average winner and loser. Trade counts. Short-borrow availability.
CHART (Fig 5, p.16): the 5-minute relative-volume curve is a steady climb across the whole 2016-2023 window with no single-year jump; the base ORB curve is flat to slightly negative until 2018 and then drifts up.

### 2e. Stop size and profit target evidence (from the QQQ/TQQQ paper, not the stocks paper)
SSRN 4416622, p.13-15, Fig 7 (3-D heatmap of average R vs stop % of ATR vs profit target), TQQQ only:
- SOURCED: best results with a tight stop (5% of 14-day ATR) and no profit target (hold to close). TQQQ 9,350% total, alpha 93%, with no slippage. The authors warn that a 5% ATR stop on TQQQ is $0.08 and "will likely be exceeded" with real fills (p.14).
- SOURCED: the 10R target gave win rate 24% and +0.13R per trade on QQQ (+0.18R on TQQQ, p.8, 11).
- CHART: along the hold-to-close row, average R falls from about 0.3R at 5 to 10% ATR to roughly 0.1R or below at 50 to 100% ATR.
- INFERRED: in R units tighter is better. In dollars per share the order flips, because R shrinks with the stop: 0.3R x 0.05 ATR is about 0.015 ATR per trade, while about 0.1R x 0.5 ATR is about 0.05 ATR. So a wider stop gives MORE absolute edge per share and LESS edge per unit of risk. With the live 38% position cap binding, return per trade is notional times per-share edge, not R times 1%, so the wider stop costs less than the R tables suggest.
- SECONDHAND: a 2021 genetic-algorithm ORB paper cited at p.5 found a profit target hurt and a stop helped.

## 3. Which stocks produce the profit

- Paper's own evidence: the edge rises with opening relative volume (Fig 4) and the paper's framing is that it comes from news-driven "stocks in play" (p.13), but it never splits by news, earnings, market cap or price. It lists catalysts but does not test them. Conclusion on p.21 says to focus on high volume, widely followed names.
- Table 4: best names are a mix of large caps and mid caps (NVDA, AMD, TSLA, NFLX, ADBE, FSLR, DDD, SWBI, RCL, W). The paper says these are retail favourites. These are ex-post winners, so they show payoff shape, not a rule.
- Table 5: worst names are mostly cyclicals and slower names (CSX, WMB, TRGP, PSX, DOW, CNP, GM). Win ratios 9 to 15%.
- Concentration: the paper gives no concentration data (no trade counts, no share of profit from top names). It does say the extreme relative-volume tail has the highest R per trade, and that there are few such names (p.15).
- Price range: not tested. Jack Pizza on the QuantConnect thread says raising the price floor from $5 to $50 reduced performance (SECONDHAND, one commenter).
- Capacity: the paper never discusses it. In the sister VWAP paper (p.9) the authors state they do not consider such systems suitable for multi-million-dollar accounts in US equities.

## 4. How the live system differs from the paper, and which way the evidence points

| # | Difference | What the paper's evidence says | Direction |
|---|---|---|---|
| 1 | 15-minute range, relative volume over the first 15 minutes | Table 3: 15m gets 42% of the 5m return, Sharpe 1.43 vs 2.81. Positive but about half. | Hurts, modestly. Not worth a rebuild mid-competition unless a 09:36 cycle is cheap. |
| 2 | Entry by polling every 15 minutes, limit order 0.1% through the last price (cancelled after two minutes if unfilled), stop anchored to the fill, vs a resting stop order that fills at the range edge | The paper's whole per-trade edge is small (section 4a). Late entry costs about as much as the edge at a typical 0.10 ATR lateness and more than the edge near the 0.5 ATR skip limit. | Hurts, material. Size depends on q and on the survival-selection offset. |
| 3 | Stop 0.5 ATR vs 0.1 ATR | Tighter is better in R (QQQ paper Fig 7), wider is better in dollars. Not testable for stocks in the paper. A polled stop cannot be tight, since there are no resting stops and the watchdog runs every 5 minutes. | Neutral to mildly hurts in R, defensible for the polling constraint. Do not change. |
| 4 | VWAP confirmation on entry | Not in the stocks paper. VWAP paper is QQQ only, 1-minute closes, always in the market. At the moment of a breakout above the range high, price is almost always above VWAP, so the filter is mostly redundant. | Neutral. |
| 5 | VWAP-cross exit at half-hour checks | Not in the stocks paper. The paper's lesson is hold to close and do not cap winners (QQQ paper p.13, p.16 lists "exiting too early" as a main operational risk). A VWAP exit is an early exit on a pullback. | Probably hurts the right tail, no direct evidence. |
| 6 | Entries allowed to 14:00 (cycles to 13:45) | The paper rests the order all day but never reports entry times. Longer ranges (30m, 60m) which proxy later breakouts are near zero (Table 3). | Likely hurts. GUESS on size. |
| 7 | Top 6 vs top 20 | Paper reports only 20. 20 is diversification. The edge is monotone in relative volume, so a smaller top-N is not harmful in itself. But with gross cap 1.4x and a 38% position cap, only three full-size positions fit, so the live set is the first three or four to trigger, not the six highest relative volume. | Neutral on the rank, hurts on order of arrival. Higher variance. |
| 8 | Candidate pool is a 20-name scout watchlist of the 400 most liquid names, not the whole market | Paper ranks across about 7,000 names after filters. The top 20 of that is a far higher relative-volume set than the top 6 of 20 names (only 5 of 20 had relative volume above 1 on day 2). | Hurts. The relative-volume rank is the paper's core mechanism. |
| 9 | Fees | Live $0.99 per order plus $0.000166 per share sold, comparable to the paper's $0.0035 per share each way (the paper is cheaper on a 126-share order and dearer above about 280 shares; at 760 shares it is about $5.3 vs about $2.1). | Neutral. About 0.5 bps per round trip on a $38k position; negligible in R. |
| 10 | Paper fills against real trade volume with a 20x rule | The paper assumes fills at the stop price. | Mixed, see section 6. |

### 4a. The late-entry problem in numbers (INFERRED, arithmetic)
Setup: stop S as a fraction of ATR, late entry d as a fraction of ATR beyond the range edge. The live stop is anchored to the fill (read from signal_rules.py), so a trade that goes straight to its stop loses about 1R whether or not it entered late. Only the trades that survive to the close or to a profitable exit give up d of price. So the cost per trade is about q x d / S in R, where q is the share of trades that do not end at the stop. If instead the stop were anchored to the range edge, every trade would pay d / S (the upper bound, shown in the middle column). The live code is the fill-anchored case.

q is not in the paper. At a 15 to 20% win rate and a 10% ATR stop, q is about 0.2 (INFERRED). At 0.5 ATR, q is plausibly 0.4 to 0.6 (GUESS).

| Late entry d (ATR) | Upper bound d/S, paper S=0.10 | Upper bound d/S, live S=0.50 | Live, fill-anchored, q=0.5: q x d/S | Live, in ATR units: q x d |
|---|---|---|---|---|
| 0.025 | 0.25R | 0.05R | 0.025R | 0.013 ATR |
| 0.05 | 0.50R | 0.10R | 0.05R | 0.025 ATR |
| 0.10 | 1.00R | 0.20R | 0.10R | 0.05 ATR |
| 0.15 | 1.5R | 0.30R | 0.15R | 0.075 ATR |
| 0.25 | 2.5R | 0.50R | 0.25R | 0.125 ATR |
| 0.50 (live skip limit) | 5R | 1.0R | 0.50R | 0.25 ATR |

Size of the paper's edge in ATR units. Edge in R times S: 0.08R x 0.10 = 0.008 ATR at relative volume above 1x; about 0.0105 ATR above 2x; about 0.016 ATR above 10x; about 0.027 ATR above 20x; about 0.038 ATR above 30x. So the paper's whole average gross profit per trade is 1 to 4% of one day's ATR in its 10%-stop frame. For the live 0.5-ATR frame the only stop-width evidence is the TQQQ heatmap, which reads about 0.05 ATR per trade at wide stops (CHART, TQQQ only, INFERRED conversion). So the break-even late-entry cost is of order 0.01 to 0.05 ATR of price per trade.

Typical late entry at a 15-minute poll. Assume the daily close-to-close standard deviation is about 0.6 ATR (stocks in play will be larger, so this is a floor), intraday volatility is flat, and the walk is driftless. A 15-minute step has a standard deviation of about 0.6 x sqrt(15/390) = 0.12 ATR; early in the session it is about 1.5 to 2 times higher. Conditional on being beyond the edge at a poll, the mean overshoot is roughly 0.8 x that step, so 0.10 to 0.20 ATR. With q = 0.5 that is a cost of about 0.05 to 0.10 ATR per trade (0.10 to 0.20R in the live frame), the same size as, or larger than, the whole average edge above (0.01 to 0.05 ATR). So late entry consumes roughly half to all of the expected profit, but it is not "many multiples" under the fill-anchored stop. The live rule allows up to 0.5 ATR (one full stop) late, where the cost is 0.25 ATR and clearly exceeds the edge.

Offsets I cannot size. (a) Polling only enters breakouts that survived to the poll, which screens out false breaks that reversed inside the interval. With a 15-20% win rate most paper trades end at the 10% ATR stop (INFERRED; the QQQ replication saw about 75% stop exits), so some of that screening is real. (b) Intraday momentum is documented (round 1 SPY leg), so a trade already beyond the range at 10:00 may continue at a higher rate than an average breakout. Both push the cost below the table, but nothing in the paper measures either. The honest statement: expectancy of the live entry is unknown and is probably between "similar to the paper's after a modest haircut" and "zero or negative". The cost of being wrong is asymmetric, and it is cheap to measure: log (fill price minus range edge) / ATR on every trade from now on.

Related independent evidence on slippage. QQQ replication by giovannibrusco: net PnL goes to zero at about 2.2 cents per share of entry slippage (about two spreads) on a QQQ system with 0.07 dollars per share gross edge (SOURCED, https://github.com/giovannibrusco/zarattini-2023-orb-qqq). mql5 replication on five index CFDs: gross +0.05 to +0.13R reproduces, net of 6 to 12% of risk in costs it is -0.08 to +0.002R, and the first-candle direction beats random direction by about 0.1R at most (SOURCED, https://www.mql5.com/en/blogs/post/776235). Tradoki: each cent of slippage on a $0.50 stop costs 0.02R; four cents round trip wipes out the 0.08R (SOURCED arithmetic, https://blog.tradoki.com/posts/opening-range-breakout-stocks-in-play-research).

### 4b. Expected size of the live edge (INFERRED, order of magnitude only)
Paper at 15-minute range: 17.4% a year, roughly 7 bps a day on a 20-slot book at up to 4x. Live: about 3 trades a day, effective risk about 0.4 to 0.9% of equity each (the 38% cap binds whenever stop distance is under 2.6% of price, which is most stocks with ATR below about 5% of price), per-trade edge perhaps 0.02 to 0.07R after a late-entry haircut. That is about 3 to 10 bps a day of expected return against about 1% a day of standard deviation. Over six sessions the expected total is under 1% against a standard deviation of roughly 2.5%. The parameters below cannot move a top-3 return rank. They can remove obviously negative-expectancy trades.

## 5. Recommendations for the remaining six sessions (19, 20, 23, 24, 25, 27 Nov)

Ranked by expected value per hour of work. Every item below is a config value or a small edit to the scripts named, in stdlib Python, and can be built and tested on paper in under a day unless noted. Evidence URL for the paper-based items: the paper PDF https://concretumgroup.com/wp-content/uploads/2026/02/A-Profitable-Day-Trading-Strategy-For-The-U.S.-Equity-Market.pdf (tables as cited); the QQQ paper https://concretumgroup.com/wp-content/uploads/2026/02/Can-Day-Trading-Really-Be-Profitable.pdf for stop and target.

1. Make the first entry cycle land at 09:46 to 09:47. What to change: scheduling (the cron for the first cycle), not strategy. Both live days had the first usable cycle at about 10:30, i.e. the first hour was missed. Evidence (paper Table 3): the edge decays with range length (5m Sharpe 2.81, 15m 1.43, 30m 0.21, 60m 0.40), so the early move carries the edge; an entry at 10:30 is closer to the 60-minute regime (INFERRED, range length used as a proxy for entry time, the paper has no entry-time split). Effect: not quantifiable in R. Build: under a day if the cycle's several-minute runtime can be shortened or started earlier. Failure: the scout and data are not ready by 09:46.

2. Tighten the lateness guard. Edit: `max_chase_stop_fraction` in config/strategy.json from 1.0 to 0.3 (that is 0.15 ATR at a 0.5 ATR stop; try 0.2 to 0.4). The entry is already a limit 0.1% through the last price with a two-minute cancel, so the guard is the only bound on lateness. Evidence: section 4a. At d = 0.5 ATR the cost is about 0.25 ATR (q = 0.5) against an edge of 0.01 to 0.05 ATR; at d = 0.15 ATR it is about 0.075 ATR. No paper or replication measures it directly. Effect: removes the entries whose lateness alone exceeds the edge. Build: one number, minutes. Failure: skips the strongest runners, which are the right tail of a 15 to 24% win-rate payoff; the paper's own best names win 17 to 24% of trades. Mitigation: log skipped names and what they did.

3. Raise `min_relative_volume` in config/strategy.json from 1.0 to 2.0. Evidence (paper Fig 4, p.14): 0.08R above 1x vs about 0.10R above 2x (CHART). Under the cumulative reading the 1x to 2x slice earns about 0.03 to 0.06R and has no net edge after realistic slippage; under the bin reading the gain is smaller (0.08 vs 0.105R). The 3x tier is a GUESS and I would not hard-code it. Cost: fewer trades and zero-trade days. On day 2 only 5 of 20 watchlist names had relative volume above 1. The bigger lever is the candidate pool: the paper ranks about thousands of names after filters, the live system ranks the scout's 20-name list. If a wider pass at 09:46 is possible (outside this slice), do it before touching the floor. Build: config edit; the wider pass is more than a day. Failure: a 15-minute relative-volume bucket shape is not in the paper (Fig 4 is for 5 minutes).

4. Entry cut-off 11:00. Edit: `entry_windows_et.orb` end in config/limits.json from 14:00 to 11:00 and the matching cron (cycles currently run to 13:45). Evidence is indirect and weak: longer ranges are near zero (Table 3) and the paper never reports entry times, so the exact time is a GUESS. Effect: removes late-day breakouts that have little time to run and carry the largest polled lateness. Build: config edit, minutes. Failure: loses an occasional afternoon trend day; the logged entry times will show whether to loosen it.

5. Keep `stop_atr_multiple` at 0.5. The paper's stocks result uses 0.1; the QQQ/TQQQ heatmap (p.14, Fig 7) says tighter is better in R but that assumes resting stops and no slippage, neither available here, and the paper itself warns a 5% ATR stop "will likely be exceeded" with real fills. Wider stops raise dollar edge per share (section 2e). Not worth testing 0.35 in six sessions. Failure to watch: the 5-minute watchdog gapping through a 0.5 ATR stop; log exit price vs stop price.

6. Hold winners to the close; drop the half-hour VWAP-cross exit while the position is up more than about +1R (the +1R level is a GUESS) and keep it as an early exit for positions not in profit. The paper's one clear exit message is no profit target, hold to the close (QQQ paper p.13, "exiting too early" listed as a main operational risk on p.16; stocks paper p.9). The VWAP exit is untested for single stocks (the VWAP paper is QQQ only, 1-minute closes). Build: a small change to the Watchdog check; under a day. Failure: a big open gain gives back before 15:50.

7. Limit order resting at the range edge: it cannot emulate a stop entry. The Moomoo simulated-order API documents only order_type 1 (limit) and 3 (market) (SOURCED, https://open.moomoo.com/api/sim-trade/input-order). A buy limit at the range high placed while price is below the high fills at the market straight away, so it buys before the breakout; a sell limit at the low placed while price is above fills at the bid. A resting limit works only as a pullback entry after price is already through the edge, which is a different strategy that the paper does not test. The live code already uses a marketable limit. If a real stop entry is wanted, test one stop-limit order on a cheap name; do not rely on it. Decision: do not build.

8. Top-N: change the order in which capital is used, not N. Gross cap 1.4x and a 38% cap leave room for about three full-size names, so the first three or four to trigger take the capital. If several candidates trigger in one cycle, size by relative-volume rank; across cycles nothing in the paper says to prefer the early trigger. Evidence: Fig 4 monotone; the paper has no top-N test. A cheap build: sort proposals by relative volume within a cycle (the script already does). Do not change `max_candidates`.

9. VWAP entry filter: leave it. At a breakout through the range high, price is almost always above VWAP, so it mostly blocks entries that already faded. Immaterial either way. No paper evidence for stocks.

10. Shorts: no evidence in the paper. Keep symmetric as the paper does. For the first short, require a borrowable name and consider a higher relative-volume bar (GUESS). The paper account's margin on shorts is 60% initial.

11. Logging for evidence: per trade, record range edge, poll time, fill price, (fill - edge) / ATR, relative volume, exit reason, R multiple, entry time. Costs nothing, supports the risk-design score and is the only way to measure late-entry cost and q on this system.

Bottom line: six sessions is about 6 to 20 trades. No result can confirm a 0.05R edge. The recommendations remove known negative-expectancy configurations (late chase, late-day entries, low relative volume, missed first hour); they cannot move the leaderboard rank by themselves.

## 6. Replication and criticism, and what it means for a paper account that fills against real volume

SOURCED facts about the paper itself: no out-of-sample period (the replication blogs say so; the paper has one 2016-2023 window in which the S&P 500 nearly tripled, p.17); costs are $0.0035 a share commission only, nothing for spread or slippage (p.10); the QQQ paper states "we assumed no slippage in fills" (p.6). The data are unadjusted for splits (p.8), so ATR, average volume and the $5 filter are computed on unadjusted prices. INFERRED consequence: a forward split makes today's volume huge against a pre-split 14-day average, which would put spurious names at the top of the relative-volume rank; this is probably a small share of the extreme bucket and would dilute rather than inflate the edge. Table 4 and 5 are chosen ex post. The universe includes delisted names, so survivorship bias is handled (p.7-8).

Look-ahead check on the relative-volume ranking: I found none in the paper's definition. Relative volume uses today's first 5 minutes against the prior 14 days (p.14), computed at 09:35, and the stop order is placed after that. Eligibility uses prior-day data. Independent code (PR #12 and the QuantConnect build) uses the same convention. (A look-ahead bug in a different ORB repo, described on alexcreed01.substack.com, cut expected value from +0.283R to +0.001R, which shows how sensitive this class of backtest is; that case is not this paper.)

Independent replications:
- QuantConnect, 2016 only: Sharpe 2.396 versus 0.836 for SPY, beta -0.04; 17 of 25 parameter combinations beat the benchmark; an ATR warm-up bug made stops too tight until fixed; commenters cite a win rate of about 17% and say the stop triggers on most trades; one says it "doesn't look good for other years" and another says it collapsed in the dot-com period but did fine in 2007-08 and had about 10% drawdown in COVID (SECONDHAND, https://www.quantconnect.com/forum/discussion/18444/opening-range-breakout-for-stocks-in-play/). No fee or slippage model stated.
- GitHub PR #12 (POB-CL-DT): the PR text says the author's own EARLIER ORB variants "all showed negative expectancy over the last 5-9 months". The PR itself adds a new test of the paper's rules (Alpaca full-market data, $0.01 per share stop slippage, same-bar stop counted as a loss, survivorship bias admitted) and reports NO results at all (SOURCED, https://github.com/patrickobirmingham-eng/POB-CL-DT/pull/12). So there is no out-of-sample number for the paper itself; this is not evidence either way. It is useful as a clean spec of a pessimistic fill model.
- QQQ paper replications: giovannibrusco reproduces the paper (1,775 trades vs 1,795, Sharpe 1.06 vs 1.12) but break-even is about 2.2 cents a share of slippage, about 75% of trades exit on the stop, and 2022 alone is 76% of the filtered PnL. mql5 five-index replication: gross reproduces, net is about zero; 2015-2017 negative in every market. A Nasdaq-ETF replication on paperswithbacktest reports a full-sample Sharpe of -0.06 (SECONDHAND page, figures inconsistent on the page).
- Criticism: danfin.net lists the unmodelled effects (spread, stop slippage, halts, short locates, impact) and no separate out-of-sample test. Tradoki flags that stop orders in the first minutes of unusually active stocks are where fills drift. No source found on capacity beyond the authors' own VWAP-paper remark.

Implications for a paper account that fills against real trade volume:
- Good: the fill model removes the paper's biggest fiction only partly. A market buy fills against actual trade prints, so spread cost is probably smaller than in real trading (GUESS; the handbook says matching uses real trade-by-trade volume with a 20x volume cap). At $38k per name in stocks with 1M+ daily volume the quantity cap will not bind. So the cost to measure is price drift between the range edge and the poll, not spread.
- Bad: the paper's resting stop entries cannot be reproduced (Moomoo sim has limit and market only). The paper's fills at the stop price are the optimistic part, and the live system gets a worse price by construction (bounded to 0.1% through last for the order itself, plus whatever lateness the poll adds).
- Gap risk on a polled 0.5 ATR stop is borne by the live system, and the paper's 10% ATR stop at the exact price is not available. Expect exits worse than the stop on fast names.
- Regime: every replication that tests other years or later years finds the edge smaller or gone after costs. Treat the paper's 0.08R to 0.38R as an upper bound.
- Six sessions is about 6 to 20 trades. No result from these sessions can confirm or reject a 0.05R edge; it is a noise draw. The sensible goal is to avoid known negative-expectancy configurations (low relative volume, late chase entries, 14:00 entries) and to log enough to show the judges disciplined risk design.

## 7. Open questions I could not resolve
- Whether the paper's 4x cap is per position or on the book.
- Win rate and average winner and loser for the relative-volume portfolio. The 15 to 20% win rate and the 5R-ish average winner (from 0.17 x W - 0.83 = 0.09 giving W about 5.4R at a 1R loser) are inferred.
- Whether Moomoo's simulated account accepts stop or stop-limit orders in practice; only the documented enum was checked.
- Whether relative volume on a 15-minute window has the same bucket shape as Fig 4. The paper only gives the 5-minute chart.
