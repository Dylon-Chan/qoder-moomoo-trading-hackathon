ISSUES

# 06 Non-option stock and ETF strategies beyond Leg 1 (ORB) and Leg 2 (SPY last half hour)

Research only. Nothing was ordered, no Moomoo tool was called, no repo file was edited. Simulated competition account, not investment advice.

Why ISSUES and not PASS: the slice is covered with sourced candidates, but (a) the strongest candidate's evidence is the authors' own backtest, with no independent replication of the noise-area rule found; (b) over the six remaining sessions no backtest Sharpe is statistically visible, so every candidate here is valued for design score and risk, not for expected P&L; (c) several claims rest on search snippets only and are labelled so; (d) earnings-gap continuation beyond the opening-range breakout was not searched (only the NVDA date was checked, and it has passed).

Label key: [S] = I opened the URL and read the text (PDFs were decompressed locally and read as text). [SS] = search-result snippet or secondary summary only, page not read in full. [I] = my inference or arithmetic. [G] = guess.

## 0. Constraints that drive the ranking (all [I] arithmetic from CONTEXT.md)

1. Stock fees are a fixed $0.99 per order plus $0.000166 per share sold. A round trip (buy + sell) is about $1.99 plus a cent or two. On $15,000 that is 1.3 bps; on $30,000, 0.66 bps; on $40,000, 0.5 bps. Small positions are therefore fee-inefficient; large ones are not.
2. Per-ticker cap is 40% of initial assets, so $40,000 in SPY. The paper's 4x volatility-target sizing (see 1.) is impossible. The system's own 15% position limit ($15,000) is tighter again; the fixed fee is still small against the paper's per-trade edge (see 1.).
3. Six sessions remain (19, 20, 23, 24, 25, 27 Nov). A strategy with a 1.3 annual Sharpe has a daily Sharpe of about 0.08. Over 6 days the expected gain is about 0.2 standard deviations of the 6-day P&L (0.08 x sqrt(6)). No result here can be distinguished from luck in the final standings. Judging weights (strategy and risk design 30%, risk-adjusted return 25%) therefore favour clarity of thesis, invalidation and kill switch over raw edge.
4. The system rule "all positions flat by 15:50 ET" conflicts with any overnight hold and with any 15:30 to 16:00 trade. That is a required design change if a candidate needs it, not a detail.
5. Calendar, all looked up:
   - 26 Nov closed; 27 Nov closes 13:00 ET [S] https://www.nyse.com/markets/hours-calendars
   - 25 Nov 08:30: Personal Income and Outlays (October) and GDP second estimate for Q3 [S] https://www.bea.gov/news/schedule (the page does not state a time zone; 8:30 is normally ET [I])
   - Nvidia reported fiscal Q3 2027 on Tue 17 Nov after the close [S] https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Sets-Conference-Call-for-Third-Quarter-Financial-Results/ . That event is already in the past, so there is no NVDA earnings gap left in the window.
   - Monthly options expiry: third Friday is 20 Nov [I] (1 Nov 2026 is a Sunday; I did not open an expiry calendar, so unconfirmed).
   - FOMC dates for the window: not looked up. The BtM paper (1.) notes high profitability on Wednesdays, possibly FOMC days.
   - Current VIX level: not found. A 18 Nov 2026 close was not retrievable in search. Read VIX at runtime.
   - On 27 Nov the "last half hour" is 12:30 to 13:00 and all 14-day time-of-day statistics were built on full days. Any time-of-day-calibrated rule should be switched off that day [I].

## 1. Ranked candidates (at most six)

### Rank 1. Noise-area intraday momentum on SPY with a VWAP trailing exit (Zarattini, Aziz, Barbon)

- Thesis: when SPY moves further from the open than its own 14-day average move at that time of day, the imbalance tends to persist, and a trailing stop at the band or VWAP rides it. [S]
- Source opened: the working paper text (version 3 Feb 2025), https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content ; abstract page https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy ; independent summary https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/
- Exact rules from the paper [S]:
  1. For each of the last 14 days and each time of day HH:MM, move = |Close(HH:MM) / Open(9:30) - 1|. sigma(HH:MM) = mean of those 14 moves.
  2. UpperBound(HH:MM) = max(Open_today, PrevClose) x (1 + sigma); LowerBound = min(Open_today, PrevClose) x (1 - sigma). The max/min with the prior close is the overnight gap adjustment.
  3. Trade only at HH:00 and HH:30. If flat and price > UpperBound, go long; if price < LowerBound, go short. Authors give the example of trades executing at 10:30 although price crossed minutes earlier.
  4. Exit when price crosses the trailing stop, again checked only at HH:00 and HH:30: longs exit below max(UpperBound, VWAP); shorts above min(LowerBound, VWAP). Everything is flat at the close.
  5. Base sizing 100% of equity; volatility-targeted version = equity x min(4, 2% / realised daily SPY vol over 14 days).
  6. Costs in the paper: $0.0035/share commission plus $0.001/share slippage, the latter from the authors' own test of more than 1,000 market orders and over $50 million notional on SPY in April 2024 (mean $0.001, median $0.0005).
- Reported results, SPY, May 2007 to early 2024 (paper Tables 2, 3, A1) [S]:
  - 1x size, band + VWAP stop: total return 380%, annual 9.7%, vol 7.7%, Sharpe 1.24, max drawdown 12%, hit ratio 43%, beta -0.03, worst day -4.8%, positive skew.
  - Volatility-targeted: annual 19.6%, vol 14.3%, Sharpe 1.33, max drawdown 25%, worst day -4.5%, beta -0.07. Buy and hold: Sharpe 0.45, max drawdown 56%.
  - Opposite-band stop only (no VWAP): Sharpe 0.61. VWAP-only stop: Sharpe 1.17 against 1.35 for band + VWAP (Q22).
  - Lookback 5 to 60 days: Sharpe 1.23 to 1.35, so the 14-day choice is not fragile (Q6).
  - Sharpe rises with VIX; the authors report about 3.5 when VIX is above 40 (few observations). Quiet days are weaker. In the worst ten S&P quarters the strategy was positive in each (Q7).
  - Authors' own post-publication update: 2024 about +32%, 2025 to January -1.2% (Q24). This is the authors' tracker, not independent.
- Sensitivity to checking only every 30 minutes: the design already trades only at HH:00 and HH:30, so a 15-minute poll is sufficient and no resting stop is needed. The paper does not test 1-minute versus 30-minute checking, so that sensitivity is not found. [S]
- Costs under the competition fee schedule [I]: about $1.99 per round trip. The paper averages roughly 1.8 trades per day (7,668 trades over about 17 years) and earns $0.09 per share per trade over the full sample (SPY averaged $247, so about 3.6 bps of notional) and $0.18 per share over the last seven years (Q23; at an SPY price of roughly $400 [G] about 4.5 bps). Converting to bps of notional, the edge per trade is about 3.6 to 4.7 bps, already net of the paper's $0.0045 per share costs. At $40,000 that is about $14 to $19 per trade; at $15,000 about $5 to $7. Our fees are about $1.45 to $1.80 more per round trip than the paper's costs, so net edge is about $12 to $17 at $40,000 and about $3.5 to $5 at $15,000. It is fee-viable inside the 15% position limit, though thin there; no limit exception is needed.
- Expected P&L over six sessions [I]: about 11 trades x $3.5 to $5 = about $40 to $55 at $15,000; about $130 to $190 at $40,000. Standard deviation per day at 1x on $15,000 is about 0.49% x 0.15 = 0.07% of equity. This is a design-quality candidate, not an alpha candidate.
- Data need [I]: 14 days of 30-minute SPY bars (13 bars per day) plus today's 9:30 open, prior close, and intraday VWAP. I could not check whether the Moomoo MCP exposes historical stock klines; verify before committing. The authors publish Python code at concretumgroup.com/coding (not opened).
- Script-ready if-then rules for a 15-minute cycle [I, built from the above]:
  - At each cycle whose clock time is within 5 minutes after HH:00 or HH:30 and between 10:00 and 15:00, compute sigma, bands, VWAP from the latest bar.
  - If flat, no entry today after 3 entries, and price > UB, buy SPY; if price < LB, short SPY.
  - If long and price < max(UB, VWAP), sell; if short and price > min(LB, VWAP), cover.
  - Flatten at the 15:45 cycle at the latest. Skip 27 Nov.
  - Cap strategy loss at 0.5% of equity per day; disable the strategy after two consecutive losing days.
- Correlation with the existing legs [I, no sourced numbers]:
  - With Leg 2: high positive. Both are long or short SPY into the close on trend days, and the 15:30 to 16:00 window overlaps. They add the same exposure, and the 40% ticker cap binds. Suggested mitigation: one SPY position manager that nets the two signals, or hand off at 15:30 (BtM flat, Leg 2 on).
  - With Leg 1: moderate positive on market-wide trend days (both follow the opening direction), low otherwise. The paper's beta of -0.03 to -0.07 to SPY buy-and-hold says it is not a market-direction bet; it does not say it is uncorrelated with ORB. [I]
- Main failure mode [S]: a reversal after entry. The paper's own example is 20 Jan 2022: strong rally, long for about 4 hours above the band, then SPY dropped almost 2% from 14:00 and closed below the lower band, a 2.19% loss on the trade under the base stop (the VWAP stop was added to limit this).
- Invalidation [I]: the 14-day average move collapses (sigma at 15:30 under about 0.3%, a no-trend regime); two consecutive days of loss on both legs of the same instrument; any 30-minute gap larger than one band width against the position.
- Feasibility verdict: feasible on 15-minute polling and market orders only; no resting stop needed because the paper's stops are themselves half-hourly. Needs the historical-bar data check. Evidence is one author team's backtest; the same authors' VWAP-trend QQQ paper drew weaker independent replications (see Rank 3). QQQ and IWM are not tested in this paper (not found).

### Rank 2. Beta governor: an SPY hedge sized to Leg 1's net beta (market-neutral construction)

- Thesis: Leg 1 is a basket of individual stocks that tend to point the same way on gap-up or gap-down days; a small SPY or QQQ offset cuts the market share of daily variance without touching stock selection.
- Evidence: none specific to ORB; this is arithmetic, [I]. For a stock with beta 1.2, market daily vol 1% and idiosyncratic intraday vol of about 3% [G], the market share of variance is 1.44 / (1.44 + 9) = about 14%, so hedging cuts that name's vol about 7%. With five same-direction names the idiosyncratic part diversifies (9/5 = 1.8) and the market share becomes 1.44 / 3.24 = about 44%, so a hedge cuts basket vol by about 25%. The paper in Rank 1 shows SPY intraday momentum has beta near zero [S], which is why SPY hedging costs it nothing.
- Rules [I]: after each Leg 1 entry or exit, net_beta_dollars = sum(beta_i x signed notional_i) using a 60-day beta (needs daily bars). If |net_beta_dollars| > 25% of equity, trade SPY opposite to bring it to 10%. Do not hedge Leg 2 (it is already SPY). Cap hedge trades at 3 per day. Remove the hedge when the basket is flat.
- Cost [I]: $1.99 per SPY round trip, up to 3 per day = about $6, or 0.6 bps of a $100,000 account. That is small, so cost is not the objection; the objections are estimation error and lag. Short SPY needs 60% initial margin.
- Correlation: by construction reduces correlation of Leg 1 with the market; it adds a short SPY position that is negatively correlated with Leg 2 on up-trend days [I]. Net Leg 1 + Leg 2 SPY exposure should be one number.
- Failure mode: betas are estimated and unstable; hedge orders on a 15-minute cycle lag fast moves; trading costs exceed variance saved.
- Invalidation: if after two sessions the hedged book's daily P&L variance is not lower than the unhedged shadow P&L computed by the script, turn it off.
- Verdict: feasible, cheap to build, and the best match to "robust risk controls, position limits" in the 30% design criterion. It is a risk overlay, not a profit source. Whether a lower daily-return variance helps the unpublished risk-adjusted formula is unknown.

### Rank 3. VWAP trend trading on QQQ (Zarattini, Aziz), as an alternative to Rank 1 rather than an addition

- Thesis: long when QQQ trades above VWAP, short when below, flat by the close. [SS]
- Source: search results and the QuantConnect forum page I opened, https://www.quantconnect.com/forum/discussion/16706 . The SSRN paper is 4631351 (not opened).
- Reported: $25,000 to $192,656 (671%) net of commissions, max drawdown 9.4%, Sharpe 2.1, 2 Jan 2018 to 28 Sep 2023; QQQ buy and hold 126%, Sharpe 0.7 [SS, from search snippet].
- Independent checks [S, QuantConnect forum page]: replications reported much weaker results; one found that after realistic spreads and out of sample it "looks a lot less exciting"; another needed a 2% deadband around VWAP to improve "very poor performance". No numbers given. Differences were attributed to the minimum price-to-VWAP distance filter, deadband, overnight holding and the one-minute wait after the open.
- Rules [I, adaptation; the paper's exact filters were not found]: at each 15-minute cycle compute VWAP from 09:30. If flat and price is more than 0.1% above VWAP (deadband [G]), buy QQQ; if more than 0.1% below, short it. If long and price falls below VWAP, or short and price rises above it, exit; at most 3 entries a day; flat by the 15:45 cycle. A 15-minute poll instead of a one-minute signal is an untested adaptation [G].
- Cost: same $1.99 per round trip; VWAP-cross rules can trade many times a day (the 200-order cap is not binding, but fees of $2 per round trip multiply).
- Correlation: highly correlated with Rank 1 (same family: intraday trend with VWAP exit); correlated with Leg 1's VWAP confirmation.
- Failure mode: whipsaw around VWAP on range days; short side loses in melt-ups.
- Invalidation: more than three VWAP flips in a day, or a loss of 0.4% of equity on the day.
- Verdict: weaker evidence than Rank 1. Pick Rank 1 or this one, not both.

### Rank 4. High-VIX-conditional large-cap or sector ETF short-horizon reversal (Nagel 2012)

- Thesis: when the VIX is high, liquidity providers retreat and prices of recent losers overshoot, so reversal returns rise. [S]
- Source opened: NBER WP 17653 text, https://www.nber.org/papers/w17653.pdf (published RFS 25(7), 2012). Findings opened: a daily reversal strategy built from five 1-to-5-day lags earns much higher returns when VIX is high; a one-point rise in normalised VIX adds 0.22 percentage points to the daily reversal return (t-stat is very large, R-squared 0.07); for large, liquid, low-volatility stocks the reversal profit is "very close to zero when VIX is low"; reversal strategies on industry portfolios earn high Sharpe ratios in high-VIX periods. Sample 1998 to 2010 [S]. The paper reports no transaction costs I could find (not found).
- Rules [I, my adaptation; the paper is daily and cross-sectional, not intraday]: only active if VIX at the 9:30 open exceeds a threshold (the paper does not give one; 30 is my guess [G]). At the 10:30 cycle, buy the sector SPDR ETF with the largest drop from the prior close under -1.5% (guess), sell at the 15:45 cycle. Otherwise do nothing.
- Cost: $1.99 per round trip on $15,000 = 1.3 bps; one trade a day.
- Correlation: with Leg 2 negative on a high-VIX down day (Leg 2 would be short or flat SPY; this is long a sector); with Leg 1 low. Fires only in stress, so dormant most days. [I]
- Failure mode: catching a falling market in a trending crash (the intraday momentum literature in Rank 1 points the opposite way in volatile regimes: BtM Sharpe rises with VIX). Daily-horizon evidence does not transfer to a same-day hold. [I]
- Invalidation: second consecutive losing day, or VIX falling below the threshold.
- Verdict: low priority, mainly a risk-aware "dormant unless stressed" leg. The key point for design is that reversal dominates when VIX is high on a multi-day horizon, while intraday trend rules also do well when VIX is high; the horizons differ (same day trend, next days reversal; Baltussen et al. say market intraday momentum "reverts over the next days" [S, https://www3.nd.edu/~zda/intramom.pdf]).

### Rank 5. End-of-day reversal in individual stocks (Baltussen, Da, Soebhag), as a Leg 1 exit tweak only

- Thesis: stocks that fell during the day tend to bounce in the last 30 minutes, driven by retail buy-the-dip and short-seller covering. [S]
- Source opened: working paper dated September 2026, https://www3.nd.edu/~zda/EOD.pdf (redirects to academicweb.nd.edu). Not peer reviewed (a working paper). Sample Jan 1993 to Dec 2024, NYSE/AMEX/Nasdaq, price above $5.
- Findings [S]:
  - Signal: return from the prior close to 15:00 (rest of day) negatively predicts the 15:30 to 16:00 return of the same stock.
  - Value-weighted quintile spread: low minus high 3.55 bps per day (t = 11.05); six-factor alpha 3.43 bps/day. Quintile L earns 3.08 bps/day, H earns -0.47 bps/day.
  - Bottom decile of losers (about 218 stocks): 4.8 bps/day, 12.85% a year, compared with 4.7 bps/day for the whole-day market. Top decile about zero.
  - The 20% largest firms: 3.21 bps/day six-factor alpha (t = 11.09). Smallest 20%: 13.06 bps.
  - Present in almost every 5-year rolling window. Not explained by gamma hedging or leveraged ETF rebalancing.
  - The authors state that after transaction costs the baseline strategy may not be exploitable by many investors.
- Cost arithmetic [I]: a long-only trade in one loser at $15,000 costs $1.99 round trip = 1.3 bps plus half-spread; the gross edge over the market in the last half hour is about 2.8 bps (4.8 minus the 2 bps average last-half-hour return reported in the paper) for the decile of extreme losers, less for large caps. Net edge is about zero to +1 bp. It does not pay under the competition fee schedule unless used as a free filter.
- Use instead [I]: a free rule inside Leg 1, no new order. The signal is the stock's own return since the prior close, not the position's P&L. So at the 15:30 cycle, a Leg 1 short in a stock that is down on the day is on the side of the late-day bounce and should be covered by then (a profit-taking rule, not a change to the 0.5 ATR stop, which stays). A Leg 1 long in a stock that is down on the day needs nothing. Intraday winners earned about zero in the last half hour (not negative), so only a mild rule is justified: no new Leg 1 entries after 15:00.
- Correlation: it is cross-sectional, so low with Leg 2 (market-level momentum) by design; the paper says the two are distinct. [S]
- Failure mode: edge is a few bps; noise dominates. Invalidation: if on the first two sessions covered late-day shorts do not show a smaller average last-half-hour loss than uncovered ones in the script log, drop the rule.
- Verdict: not viable as a standalone leg here; a useful free rule inside Leg 1.

### Rank 6. Overnight hold of SPY or QQQ (close to next open). Not recommended.

- Thesis: most historical equity return accrues between close and open. [S]
- Evidence opened:
  - Boyarchenko, Larsen, Whelan, NY Fed Liberty Street 1 Jul 2026: the 2:00 to 3:00 a.m. ET window of E-mini futures, which earlier earned about 3.7% a year (more than 60% of the E-mini S&P 500's 5.9% close-to-close return), has averaged "close to zero since 2021" (1,245 trading days 2021 to 25). Same for Nasdaq-100 and Dow futures. This covers only that futures window, not SPY close-to-open; the post reports no SPY figure. https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/
  - Earlier NY Fed post (1998 to 2019 futures): overnight 2.6% a year against 4.3% close-to-close; around 3.6% in the 2 to 3 a.m. window. https://libertystreeteconomics.newyorkfed.org/2021/05/the-overnight-drift-in-us-equity-returns
  - Falken (substack): the anomaly was strong before about 2009 and weakened; the overnight ETF NSPY ran July 2022 to August 2023 and closed after overnight SPY returns were negative over that year. https://efalken.substack.com/p/the-equity-overnight-anomaly-etfs
  - CXO guide: overnight edge in SPY is unstable across subperiods; a turn-of-month overnight SPY strategy earned 0.0% net CAGR with a -39% drawdown after 0.06% friction per round trip (1993 to 2022). https://www.cxoadvisory.com/guides/intraday-overnight/
  - Cooper, Cliff, Gulen (1993 to 2006) average overnight minus daytime spread for SPY 0.068% [S via https://www.cxoadvisory.com/calendar-effects/buy-at-the-close-and-sell-at-the-open]. Lou, Polk, Skouras (JFE 2019) is about cross-sectional momentum being earned overnight [SS, https://researchonline.lse.ac.uk/id/eprint/119010]. Knuteson arXiv 2010.01727 is the author's own claim, not read [SS].
  - Recent SPY close-to-open numbers for 2023 to 2025: not found.
- Cost [I]: about $1.99 per round trip = 0.5 to 1.3 bps against about 1 bp a night historically (SPY close-to-open for 2021 to 2025 not found; Robot Wealth's charts show persistence to May 2024, the NY Fed futures window shows none since 2021).
- Effect on a daily-return risk metric [I]: adds the overnight gap to the next day's return, which cannot be stopped (no resting orders; the first poll after the open already includes the gap). It raises daily volatility for a near-zero expected return, and conflicts with the flat-by-15:50 rule.
- One-off to note: 25 Nov close to 27 Nov open spans the Thanksgiving closure; I found no source on a pre-holiday drift in my search and make no claim.
- Correlation: positive with Leg 2 on up days (same instrument); not independent.
- Verdict: reject. The evidence on recent SPY close-to-open is mixed (persistence to May 2024 in one chart, a faded 2 to 3 a.m. futures window, a failed overnight ETF), the edge is about 1 bp a night against 0.5 to 1.3 bps of fees, the gap cannot be stopped on a 15-minute poll, and it conflicts with the flat-by-15:50 rule.

## 2. Strategies examined and rejected or not found

- Gap fade and "gap and go" on SPY [SS]: vendor base-rate pages and a retail blog only. One dataset says large up-gaps (1% or more) filled same day only about a quarter of the time and averaged positive open-to-close, which favours continuation for large gaps, not fading; a futures test of gap fade found the edge indistinguishable from noise but with unclear method. No peer-reviewed evidence found. Gap continuation is already what the opening-range breakout trades, so no new leg. Correlation [I]: with Leg 1 very high (same signal); with Leg 2 low. Earnings gaps: none left in the window for NVDA (17 Nov already passed); other earnings dates were not searched.
- First half hour predicts last half hour for individual stocks and sector ETFs: Gao et al. (JFE 2018) test SPY and nine equity-index ETFs; the 2021 JFE paper (Baltussen, Da, Lammers, Martens) covers more than 60 futures with Sharpe 0.87 to 1.73 at asset-class level [S, https://www3.nd.edu/~zda/intramom.pdf]. For individual stocks the EOD paper finds the opposite sign (reversal, see Rank 5). No sector-ETF evidence found. Side finding for Leg 2 [S, same JFE paper]: the return from the prior close to 15:30 (rest of day) has higher out-of-sample R-squared than the first-half-hour return, and when the two disagree the rest-of-day signal predicts better. Momentum is also stronger when dealers are net short gamma (this needs dealer gamma data not obviously available here) and it reverts over the next days.
- ETF pairs or spreads (SPY vs QQQ vs IWM) [SS]: no study of that trio found. General pairs-trading evidence says profits mostly vanish after costs; one ETF pairs study (NYSE Arca 2001 to 2016) found the lower arbitrage risk outweighed by higher market efficiency. Two legs of fees (about $4 round trip) on a spread of a few bps. Reject. Correlation [I]: low with Leg 2, low with Leg 1 (market-neutral by construction).
- Leveraged and inverse ETF gamma flow: the end-of-day rebalancing is the explanation for Leg 2, not a new strategy. Baltussen et al. cite Cheng and Madhavan (2010): leveraged ETF rebalancing was 16.8% of market-on-close volume on a day the market moved 1% and 50.2% on a 5% day (as of Feb 2009) [S, https://www3.nd.edu/~zda/intramom.pdf]. A 15-minute window was not confirmed by any source; sources say "last hour" or "near the close". Trading the leveraged ETFs themselves adds path-dependent decay and a 3x notional against the 40% per-ticker cap (40% in a 3x fund is 120% index exposure), which looks like skirting the cap. Not recommended. Correlation [I]: with Leg 2 very high (same flow, same window, same direction).
- Short-horizon reversal in large caps beyond Nagel [SS]: the one search found net profitability only in the largest stocks, mixed after-cost results, and Connors RSI(2) results come with zero-cost assumptions and a 2016 to 2026 test on an S&P CFD of 1.7% a year; no clean SPY 2010 to 2024 figure. RSI(2) rules need an overnight hold. Not pursued.

## 3. Using the allowed margin (2x)

- Arithmetic [I]: leverage L scales mean and standard deviation by L, so Sharpe is unchanged before financing and falls a little after the 4.8% margin interest on the borrowed part. Return divided by maximum drawdown is also unchanged, so neither a Sharpe-like nor a return/drawdown score improves with leverage. What changes is the chance of tripping the 1% daily loss stop and the 4% kill switch, and the size of overshoot between 15-minute polls.
- Intraday-only positions may not accrue margin interest in the simulator [G, unconfirmed].
- The BtM paper's volatility-target sizing ran up to 4x [S]; the 40% ticker cap blocks that here. Holding the same S&P 500 exposure through several ETFs (SPY, VOO, IVV) would circumvent the cap in spirit; not recommended given the design-quality criterion [I].
- Recommendation: stay at or below 1x gross for these legs. Leverage buys absolute return, not the risk-adjusted score.

## 4. What I did not find

- Independent out-of-sample replication of the noise-area rule: not found. The authors' own tracker covers to January 2025.
- Any source on QQQ or IWM results for the noise-area rule: not found.
- 30-minute versus 1-minute check sensitivity: not tested in the paper.
- SPY close-to-open numbers for 2021 to 2025: not found (the NY Fed result is for futures at 2 to 3 a.m.).
- Nagel's tables for a VIX threshold and costs: not found.
- Earnings-gap continuation beyond the opening-range breakout: not searched; only the NVDA date was checked (passed).
- Moomoo MCP historical kline availability for stocks: not checked (no Moomoo tool calls allowed).

## 5. Sources opened (decompressed locally where PDF)

- BtM paper: https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content
- SFI abstract: https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
- CXO summary of BtM: https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/
- Baltussen, Da, Lammers, Martens JFE 2021: https://www3.nd.edu/~zda/intramom.pdf
- Baltussen, Da, Soebhag EOD reversal (Sept 2026): https://www3.nd.edu/~zda/EOD.pdf
- Nagel: https://www.nber.org/papers/w17653.pdf
- NY Fed 2026 and 2021 posts: see Rank 6
- CXO overnight pages, Falken, Robot Wealth (https://robotwealth.com/revisiting-overnight-vs-intraday-equity-returns/: effect persisted through May 2024 in charts, no Sharpe or costs given)
- QuantConnect forum on VWAP replication: https://www.quantconnect.com/forum/discussion/16706
- NYSE hours, BEA schedule, Nvidia IR: see Section 0
- Search-snippet only: Gao et al. JFE 2018 (R-squared 1.6% in-sample, 1.2% out-of-sample per one search result), Lou/Polk/Skouras JFE 2019, Knuteson, Cooper-Cliff-Gulen original, gap pages, ETF pairs and reversal summaries, Connors RSI(2) pages.
