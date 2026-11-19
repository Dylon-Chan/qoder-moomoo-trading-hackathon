# 02 Long-option directional intraday: research report

**Verdict: ISSUES.** The slice is covered and every candidate has rules, sources and costs. But no source I opened tests a long option on an intraday-momentum or ORB signal. Every "option wrapper" statement below is **inferred** from share-based backtests plus my own Black-Scholes arithmetic. The honest base rate for long 0DTE buying is negative, and the break-even I compute is larger than the published per-trade edge. Treat all candidates as speculative satellites, not as the main engine.

Labels: [S] sourced from a page I opened, [I] inferred, [G] guess/assumption. Nothing here was run against Moomoo; no orders, no tools called.

## 1. Evidence: what each source measured

| Source (opened?) | Measured | Period / costs | Result |
|---|---|---|---|
| Zarattini, Aziz, Barbon, "Beat the Market" SFI 24-97. Full text opened via https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content ; abstract https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy | **Shares of SPY only. No option test.** Noise-Area breakout, trades only at HH:00 and HH:30, exit at close or on cross of current band/VWAP. | 2007 to Apr 2024, 1-min data. Costs: $0.0035/share commission + $0.001/share slippage. | Base (opposite-band stop): Sharpe 0.61. Band+VWAP stop: Sharpe 1.24, 43% hit, 7,668 trades. Plus volatility-targeted leverage (cap 4x): 19.6%/yr, Sharpe 1.33, MDD 25%. FAQ Q15: with I-Star impact model Sharpe 1.17. Average profit $0.09/share per trade on an average SPY price of $247 (about 3.6 bps); $0.18 over the last 7 years. Trade hit ratio 37%. [S] |
| Same paper, conditioning tables | Sharpe rises with VIX at the open (about 1.5 when VIX>6, about 3.5 when VIX>40). Daily-pattern table: "Trend" row is the **day after** a trend day: no edge (t -0.24). Best lookback 90 days and Volatility Multiplier about 1.5 improve Sharpe (Fig 9, Q6). Lower 5-day RSI predicts higher profit (beta -3.25, p 0.001). FAQ Q18: trend returns pause at lunch and resume strongly from 14:00 to the close. | | [S] |
| Zarattini, Barbon, Aziz, "A Profitable Day Trading Strategy for the US Equity Market" SFI 24-98. Opened via https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content | Shares only. 5-minute ORB on stocks in play, **10% of ATR stop**, exit at the close. | 2016 to 2023, $0.0035/share. | 5m-ORB+RelVol: Sharpe 2.81, 48% daily hit. 15m-ORB+RelVol: Sharpe 1.43, 44.7% hit. Average trade -0.02R when relative volume <100%, +0.08R above 100%, +0.38R above 30x. Best-stock win ratios per trade about 20% (large rare winners). [S] |
| Beckmeyer, Branger, Gayda, "Retail Traders Love 0DTE Options... But Should They?" Dec 2023 version: https://wp.lancs.ac.uk/fofi2024/files/2024/04/FoFI-2024-146-Leander-Gayda.pdf (opened, text extracted) | Cboe trade-level SPX data, retail flagged by auction codes (single-leg, multi-leg). | Feb 2021 to Sep 2023. Effective spread retail 6.0% calls / 5.0% puts (non-retail 12.5% / 9.6%). | Retail lost $241k a day on average, $350k a day after daily expiries (16 May 2022); more than $125M in total, over $90M of it transaction costs. Single-leg losses over $100M. Long positions lose, short positions profit even after fees. Margin-adjusted return of a single put -5.6% mean, call -9.4% mean; median about -0.7%; more than 25% of single-leg trades expire worthless; 5% best trades +180%. Put and call spreads: median +3.0% / +3.3%, mean about 0. [S] Caveat: SPX index options, retail price-improvement fills; SPY is a different product. |
| Bogousslavsky and Muravyev, "An Anatomy of Retail Option Trading" (Aug 2024), https://www.lsu.edu/business/files/event-files/2025-finance-mardi-gras/retail_option_trading_v2.pdf (opened, text extracted) | Verified trader-journal data, 5,182 traders, 2.4M parent trades. | 2020 to 2022. | Average option trade -0.9%; option purchases -3.95%; naked sales +20%. 0DTE trades lose 4.7% more than other trades (univariate), 2.95% with controls. 0DTE: 93.3% start with a purchase. 0DTE average trade -4.6% versus about 0 for others. Quoted spreads 5% to 10%. [S] |
| Almeida, Freire, Hizmeri, "0DTE Asset Pricing" (May 2025), https://fmai.memberclicks.net/assets/docs/Derivatives2025/Almeida.pdf (opened, text extracted) | SPXW 1-min bid/ask data, 1,815 dates, Jan 2012 to Mar 2025. | Buys at ask / sells at bid in the cost version. | ATM delta-hedged calls and straddles have significantly negative average returns (long vol pays a premium). Call returns low overall and very negative at high strikes; puts negative, esp. OTM. The "mispricing" trade that was profitable after costs before 2022 dissipates after daily expiries. Relative spread is lowest and stable 10:00 to 14:00, widest at the open and close. [S] |
| Agarwal, Ghosh, Prabhala, Zhao (India), https://www.cfr-cologne.de/download/workingpaper/cfr-25-09.pdf | Only the abstract was read. Retail Indian index-option traders make short-duration directional bets, especially as options converge to 0DTE, and lose significantly. | 2025 | [S] abstract only |
| Vilkov, "0DTE Trading Rules" (SSRN 4641356) | **SSRN returned 403. Not read.** Secondary only: CXO summary (paywalled) https://www.cxoadvisory.com/equity-options/0dte-strategy-outcomes and a blog https://hulltactical.com/2026/07/08/0dte-options-tiny-edge-huge-distribution/ | Sep 2016 to May 2023 (CXO) / Jan 2024 (blog); positions opened 10:00, 13:00, 15:00 and held to expiry; gross of costs. | Simple unhedged calls, puts, straddles, strangles, spreads "seldom paid off gross of costs"; median returns mostly negative; average P&L not significant; P&L driven by realised skewness. No rule named profitable. [S, secondary] Exact figures: not found. |
| Bandi, Fusari, Renò, "0DTE Option Pricing" | **Not opened.** Search showed only conference listings; it is a pricing model paper (intraday data Jan 2014 to May 2023), not a trading-rule test. | | Not found / not relevant to rules |
| Cboe, "0DTEs Decoded" 2 May 2025, https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact | Structure only: about 2M SPX 0DTE contracts a day, retail 50% to 60%, more than 95% of trades limited-risk (long or spreads), customer flow balanced. | | No performance data in the page. [S] |
| ipresage vendor study, https://www.ipresage.com/research/optimal-dte-study | Long ATM calls by DTE bucket, NBBO-modelled spreads, **entered at the close**, held to expiry or 100% profit target. | 2020 to 2025 | 0-1 DTE long ATM calls: win rate 37.2%, average -11.3%, average winner +89.7%, average loser -78.4%. Vendor post, not peer reviewed, not an intraday hold. [S, weak] |
| Baltussen, Da, Lammers, Martens, JFE 2021 (abstract via https://pure.eur.nl/en/publications/hedging-demand-and-market-intraday-momentum/ search snippet) | Last-30-minute momentum, link to short-gamma hedging. Already used by Leg 2. | | [S, abstract] |

Not found: any published test of long options on the Noise-Area or ORB signals; any 0DTE long-option intraday-momentum backtest with real quotes.

## 2. The honest base rate

- Retail 0DTE buyers lose on average: single-leg buy trades, high-IV entries and put buying drive losses; about 60% of daily losses are transaction cost [S, Beckmeyer Dec 2023].
- More than a quarter of single-leg trades go to zero; the median is near zero and the mean is negative because the winners are rare [S, Table 4].
- Reasons, from the papers: (1) spreads of 5% to 10% round trip on cheap contracts; (2) 0DTE implied variance exceeds realised variance (variance risk premium), so a long-gamma position pays it; (3) theta is front-loaded to the afternoon; (4) buyers favour lottery-like OTM/ATM strikes at expensive IV; (5) the edge from "mispricing" vanished once daily expiries arrived [S, Almeida].
- Vendor figure for long 0-1 DTE ATM calls: 37% win, -11% mean [S, weak].
- Implication: a long option only beats stock if the underlying signal produces a realised move bigger than what the option already priced, after about 1% to 5% spread plus theta. That is the untested thesis in every candidate below [I].

## 3. Break-even arithmetic (my model, not market data)

Method [I/G]: Black-Scholes, r 4%, time counted in trading hours, flat vol. **SPY: spot 700 (guess; scale by the real price) and 16% IV (guess).** Stock: spot 150 at 50% IV, and spot 300 at 35% IV (guesses). Buy at ask, sell at bid, spread shown as a percentage of mid (guess; to be replaced by the live quote). Fees from CONTEXT: per order max($0.65 x n, $1.99) + $0.318 x n. **One contract is $2.31 a side, $4.62 round trip; two contracts $5.25.** The per-order minimum binds up to 3 contracts. Entry 10:00, hold 3 hours unless stated.

| Instrument | Premium / contract | Delta | Decay if price flat | Break-even underlying move (1 ct) | Fee as % premium |
|---|---|---|---|---|---|
| SPY ATM 0DTE, 1% spread | $269 | 0.50 | 30% | 23 bps | 1.7% |
| SPY 0.70d 0DTE, 2% | $481 | 0.70 | 14% | 15 bps | 1.0% |
| SPY ATM 1DTE, 1% | $387 | 0.50 | 14% | 17 bps | 1.2% |
| SPY 0.70d 1DTE, 2% | $692 | 0.70 | 7% | 13 bps | 0.7% |
| SPY 0.70d 0DTE, enter 14:30 hold 1h, 2% | $241 | 0.70 | 19% | 9 bps | 1.9% |
| Stock $300, 35% IV, 0.70d 1DTE, 2% / 4% | $641 | 0.70 | 7% | 27 / 33 bps | 0.7% |
| Stock $150, 50% IV, 0.70d 1DTE, 3% / 5% | $453 | 0.70 | 7% | 43 / 51 bps | 1.0% |
| Stock $150, 50% IV, 0.70d 5-day weekly, 5% | $712 | 0.70 | 2.5% | 55 bps | 0.65% |
| SPY debit vertical 1DTE (long 0.65d / short 0.35d), 1% / 3% per leg | $377 per 1 ct | about 0.3 net | about 2% | 8 / 15 bps, but 4 orders, fee $9.23 RT = 2.4% of debit | |

Reading it [I]:
- DTE matters less than delta: 0.70 delta beats ATM because less premium is time value. Going from 0DTE to 1DTE halves decay for SPY. For stocks with 5% spreads, DTE beyond 1 does not help because the spread, not theta, sets the break-even (about spread/delta).
- Leverage (elasticity = delta x S / premium): SPY ATM 0DTE about 130x, 0.70d 1DTE about 100x, stock 1DTE 0.70d about 23x to 33x, 5-day weekly about 15x.
- **Edge versus cost.** The published per-trade edge is about 3.6 bps of SPY (Zarattini average $0.09 on $247; about 3.6 bps again at the recent $0.18). For stocks in play the paper's 0.38R at >30x relative volume, with R equal to 10% of ATR (about 0.3% of price), is about 11 bps. The break-evens above are 13 to 55 bps. So on mean edge alone, an option wrapper loses. It can only win through right-tail convexity: the shares strategy wins about 40% of trades and a few trend days carry the profits, and a long option keeps those. **This is untested** [I]. A no-stop option is also a different strategy from the 10% ATR-stop ORB the paper tested.
- Per-poll lag [I/G]: the paper acts at HH:00 and HH:30 bar closes; the system polls every 15 minutes with minutes of latency, so entries chase about one bar. For a 0DTE ATM that costs about 3% of premium per 30 minutes at 10:00 and more in the afternoon.

## 4. Sizing and fees at the risk budget

- Risk per trade 0.25% of $100k = $250; 0.5% = $500. **Size on the full premium**, because a 15-minute poll cannot enforce a 50% premium stop and the overshoot is exactly what the option was meant to remove.
- At $250, a SPY ATM 0DTE ($269 at my guessed price), 0.70d 0DTE ($481) and any 1DTE ($387 to $692) **do not fit**: 0 contracts. At $500: 1 contract of ATM 0DTE or one 0.70d/1DTE contract only if the premium is under $500. So either lift the 0.25% to about 0.5% for option legs, or the candidates are infeasible at SPY prices (SPY premium scales with the real SPY price; check live).
- Fee drag at 1 contract: $4.62 round trip = 1% to 1.9% of premium. At 2 contracts $5.25 = 0.4% to 1.1%. Spread plus theta dominate, not fees.
- Delta-notional is large relative to risk: one 0.70d SPY contract is about $49k of delta exposure for a $481 premium. If the system's 15% position / 100% gross limits are applied to delta-notional, the option leg can never be placed. Apply them to premium paid for options (design choice; the competition's 40% per-ticker cap excludes options per CONTEXT).
- Order caps are irrelevant: 1 to 3 contracts is far below the 1,000-contract cap and the volume x 20 fill rule on SPY/QQQ. On single-name weeklies, thin trade-by-trade volume can leave exits partially filled [I].

## 5. Scriptable selection and exit rules (common to all candidates)

Data availability [S from https://open.moomoo.com/api/biz/mcp/tools, partial read]:
- `quote_option_chain` returns contract list only (code, strike, expiry, side); **no bid, ask, greeks, volume or open interest**.
- `quote_option_screen` returns bid_price, ask_price, volume, open_interest, implied_volatility, delta, gamma, vega, theta (via `field_filter`; default returns only volume, price, IV, id). Build selection on it; whether it can be filtered by one underlying and expiry is **not confirmed**.
- `quote_option_expiration_date` returns expiration dates and days to expiry. **Do not assume single-stock Monday to Thursday expiries**: Cboe listing rules for SPY, QQQ and IWM allow Monday to Thursday expiries in addition to Fridays, but I could not confirm single-stock daily lists (search snippets only, filings not opened). The script must read the expiry list and fail closed.
- The Noise Area needs 14 days of intraday SPY/QQQ bars at each time of day. I did not verify that the MCP can supply them. If not, use the ORB or a daily-ATR fallback.

Contract rule (pick the first expiry that satisfies):
1. Underlying SPY or QQQ: expiry with DTE = 1 trading day (use 0DTE only for the late-day candidate). Stock: nearest expiry with at least 1 full trading day left; prefer the nearest weekly if it is within 5 days and spreads pass.
2. Delta: choose the contract with |delta| nearest 0.70, accept 0.60 to 0.80. Fallback if the screen omits delta: pick the strike about 0.5 x daily ATR in the money.
3. Liquidity gates [G, thresholds are mine]: SPY/QQQ spread <= 3% of mid and <= $0.05; stock spread <= 5% of mid and <= $0.15; open interest >= 1,000 (SPY/QQQ) or >= 500 (stock); today volume >= 200 (stock) / 1,000 (SPY/QQQ); premium >= $1.50; IV not above its own 5-day median by more than 30% (avoids post-event IV crush); skip names reporting earnings in the session.
4. Entry: limit at ask (buy) after the signal on a poll, cancel if unfilled within one poll, never chase twice.
5. Exits, checked every poll, whichever comes first:
   - signal exit: price back inside the noise band or through VWAP (Zarattini rule) for the underlying;
   - time stop: 1DTE flat by 14:30 or 3 hours after entry; 0DTE flat by 15:30 and **always before 15:45**, because an in-the-money 0DTE auto-exercises into about $70k of SPY, and forced liquidation if funds fall short (CONTEXT);
   - profit target: sell half at +100% premium, trail the remainder with the VWAP rule [G; the vendor study used a 100% target for debit trades];
   - premium stop: bid <= 50% of entry premium. This is a poll-based check, not a resting order. It limits nothing beyond the premium already at risk [I].
6. 27 Nov: market and options close early (NYSE: 1:00 pm ET, 1:15 pm for eligible options), so flat by 12:30 ET [S, https://www.nyse.com/trade/hours-calendars]. A "1DTE" bought on Wed 25 Nov expires Fri 27 Nov because Thu 26 Nov is a holiday (S, same page for the holiday; the expiry mapping is I).

## 6. Calendar for 19 to 27 Nov 2026 (sourced where possible)

- 26 Nov closed; 27 Nov early close 1:00 pm ET [S, NYSE page above].
- Wed 25 Nov 8:30 ET: Q3 GDP second estimate and October PCE [S, secondary calendar https://fedratecalc.com/us-economic-calendar/november-2026/, last reviewed Sep 12 2026; not confirmed on BEA]. Gap risk on the 25 Nov open for any 1DTE held overnight (none should be held).
- 18 Nov 14:00 ET October FOMC minutes, 17 Nov after close Nvidia earnings, 19 Nov Walmart pre-market, and Intuit, Ross, Gap after close; 19 Nov Barr speaks 14:15 ET [S, secondary: https://stockhub.kr/en/insights/macro-weekly-20261116]. Post-Nvidia IV is already reset; names reporting after the 19 Nov close carry elevated IV and are crush risks for next-day longs.
- Monthly option expiry 20 Nov: third Friday [I, not sourced].
- I did not confirm the 24 and 25 Nov corporate calendar.

## 7. Ranked candidates (at most 5, each in the required format)

All share: not a recommendation to trade real money; simulated account only; ISSUES because the option wrapper is untested.

### Candidate 1 (rank 1): SPY/QQQ Noise-Area breakout through a 0.70-delta 1DTE long option
- **Thesis:** when SPY or QQQ leaves its 14-day time-of-day noise band, demand/supply imbalance persists into the close, and a long ITM 1DTE option captures the move with the premium as the only risk [I wrapper on S signal].
- **Rules** (evaluate on polls at :00 and :30 only, matching the paper):
  1. Bands: for each HH:MM, sigma = mean over previous 14 days of |Close(HH:MM)/Open(9:30) - 1|. Upper = max(Open, prior Close) x (1 + VM x sigma), lower = min(Open, prior Close) x (1 - VM x sigma). Use VM = 1.5 (paper's best risk-adjusted, Fig 9; base case uses 1).
  2. If 10:00 <= time <= 14:00 and price > upper and price > VWAP: buy call; if price < lower and price < VWAP: buy put. Skip if a position is already open.
  3. Gates: SPY/QQQ spread <= 3% mid; 0.70d 1DTE contract; no entry on 27 Nov after 11:00.
  4. Exit: price back inside the band or through VWAP at a :00/:30 poll; or time stop 14:30 (1DTE) ; or hard flat 15:30; target +100% sell half; premium stop bid <= 50% of entry.
  5. Day filter (optional, from paper): prefer trading after a low 5-day RSI; skip the day after a trend day.
- **Evidence:** SFI 24-97 [S, URL in section 1]: 2007 to Apr 2024, shares, Sharpe 1.24 to 1.33, trade hit 37% to 43%, costs $0.0035 + $0.001 per share. No option test: not found.
- **Cost per round trip** at 1 contract (SPY about 700 [G], IV 16% [G]): fees $4.62 + spread 2% of $692 = about $14 + theta about 7% of premium on a flat 3-hour hold (about $48). Total at-risk $692 (about 0.7% of equity, above the 0.5% budget). Break-even about 13 bps of SPY versus about 3.6 bps published mean edge [S/I].
- **Feasibility:** sized on the full premium, one 0.70d 1DTE SPY contract costs more than the 0.5% budget at 700; at QQQ prices it may fit; the 0.25% limit does not fit at all. Needs the 14-day intraday bar history from MCP (unverified). Passes 200-orders and 1,000-contract caps. Needs the "flat by 15:45" rule on every session; 27 Nov must be flat by 12:30.
- **Main failure mode:** mean edge (about 4 bps) is far below break-even (13 bps); only right-tail trend days can pay. With at most 6 sessions and 0 to 1 signals a day, the sample cannot confirm or refute it.
- **Invalidates:** two consecutive losing signals; any day with spread > 3% at the entry poll; realised move after entry below the break-even at the first :30 poll; no 14-day bars available.

### Candidate 2 (rank 2): late-day (14:00 to 15:30) trend continuation through a 0.70-delta 0DTE long option
- **Thesis:** Zarattini's intraday seasonality (trends resume strongly from 14:00) and the last-half-hour momentum literature give a short-hold setup where the option's decay is short and break-even is smallest (about 9 bps) [S/I].
- **Rules:** at :00/:30 polls from 14:00 to 15:00, if the Noise-Area breakout is already in force (price above upper band and VWAP for long, below lower and VWAP for short) and the 10:00-14:00 move from the open is in the same direction: buy a 0.70d 0DTE call or put in SPY or QQQ. Exit at the next VWAP/band loss, at a +100% premium target (sell half), or hard flat 15:30 (never hold into 15:45 because of auto-exercise). Overlaps Leg 2 in signal; this only swaps instrument, so do not run both on the same side [I].
- **Evidence:** Zarattini FAQ Q18 chart (trend strength from 14:00 to close) [S]; Almeida et al. show relative spread stable 10:00 to 14:00 and widest near the close [S]. Last-30-minute momentum: Baltussen et al. abstract [S]. No option test: not found.
- **Cost per round trip:** one 0.70d contract about $241; fees $4.62 (1.9% of premium) + 2% spread (about $5) + flat decay 19% for a 1-hour hold (about $46). Break-even about 9 bps of SPY.
- **Feasibility:** fits $250 only at SPY prices where the premium is under $250 (marginal; check live). Late-afternoon spreads widen [S]; the 0DTE ITM-at-close auto-exercise is a hard failure mode, so the time stop is the control. Dies on 27 Nov (1:00 close, trade window gone).
- **Main failure:** short windows plus theta acceleration; entries lag by one 15-minute poll.
- **Invalidates:** spread > 3%; premium > budget; no breakout in force by 15:00; after one loss that day.

### Candidate 3 (rank 3): ORB signal on top-relative-volume mega-caps via a 0.70-delta weekly/1DTE long option
- **Thesis:** use the existing 15-minute ORB direction only on stocks in play with extreme relative volume and tight option quotes, and use the long option so that gap and overshoot losses are capped at the premium [I].
- **Rules:** use Leg 1's signal (not re-specified here). Option gates: underlying price >= $100, relative volume >= 3x (paper's gradient: -0.02R under 1x, 0.08R at 1x, 0.38R at 30x, S), option spread <= 4% of mid and <= $0.15, OI >= 500, volume >= 200, nearest expiry with at least one trading day left, delta 0.65 to 0.80. Exit with Leg 1's VWAP exit, or 3 hours, or flat by 15:30; target +100% sell half; premium stop bid <= 50%.
- **Evidence:** SFI 24-98 [S]. Shares only; the paper's 10% ATR stop differs from the system's 0.5 ATR stop, so its mean-R numbers do not transfer. Option evidence: not found.
- **Cost per round trip:** stock $300 at 35% IV, 0.70d 1DTE: premium $641, fees $4.62, spread 2% to 4% (about $13 to $26), flat decay 7% (about $45). Break-even 27 to 33 bps; at $150/50% IV with 3% to 5% spread: 43 to 51 bps. The paper's R is about 0.3% of price at 10% ATR; the 0.38R mean at >30x is about 11 bps, so break-even is 2.5x to 5x the published edge [I].
- **Feasibility:** thin single-name weeklies may partial-fill on exit (simulator trade-volume rule x 20); expiry list must be read; premium $450 to $700 usually exceeds the 0.25% budget. IV crush on post-earnings names and event days can cut the premium even if the underlying moves right.
- **Main failure:** spread-driven break-even above the edge; selection bias, because the highest relative volume names have the widest and most volatile option quotes.
- **Invalidates:** spread > 4%; no expiry beyond the current day; underlying signal already outside its gates; implied vol above its 5-day median by 30%.

### Candidate 4 (rank 4): debit vertical (long 0.65d / short 0.35d, 1DTE) on the Noise-Area signal
- **Thesis:** the published retail data show spreads lose less than naked longs, and a vertical cuts theta and the effect of IV level; the cost is capped upside, which removes the tail the thesis relied on [S for the retail data, I for the thesis].
- **Rules:** same entry/exit as Candidate 1; leg selection: buy the strike nearest 0.65 delta, sell the strike nearest 0.35 delta, same expiry. Enter the long leg first; if the short leg is not filled within one poll, close the long leg at market. Exit both legs together. Max loss = debit.
- **Evidence:** Beckmeyer et al. Table 4: median margin-adjusted return of put spreads +3.0%, call spreads +3.3%, mean about zero; single-leg mean -5.6% / -9.4% [S]. No test with a momentum signal: not found.
- **Cost per round trip:** SPY, 1 spread: debit about $377 (at the guessed prices), four orders, fees $9.23 (2.4% of debit); at 2 spreads $754, fees $10.50 (1.4%). Break-even about 8 bps (1% per leg) to 15 bps (3% per leg). Max gain about equal to the debit.
- **Feasibility:** CONTEXT says spreads are placed as separate leg orders. Each leg uses the order allowance; legging risk is real because the system polls every 15 minutes; one-leg-filled states need a script branch. A debit of about $377 fits the 0.5% budget only for 1 spread; at 0.25% it needs a narrower or cheaper spread.
- **Main failure:** legging, plus small payoff relative to the four fees.
- **Invalidates:** either leg's spread > 3% or a state with one leg filled for more than one poll.

## 8. Recommendation on use inside the competition

- Only 6 sessions remain (19, 20, 23, 24, 25, 27 Nov), with at most about one signal a day: no statistical validation is possible. Use these as risk-design evidence ("defined risk replaces the stop"), not as a return engine.
- Cheapest useful test: run Candidate 1 in **shadow mode** (log the signal, the candidate contract's bid/ask/delta at each poll and the exit mark) for the first session before sending any order; compare realised move with the break-even in section 3.
- Keep contract count at 1 to 2 and apply caps to premium paid. Do not size up after a win.

## 9. What I did not do or could not confirm

- Did not read Vilkov's paper (SSRN 403), Bandi-Fusari-Renò (pricing paper, never opened), the SEC DERA PDF (encrypted), and the full Moomoo tools page (580k characters, only chunks 0 to 400k and the last 80k scanned, with `quote_option_chain`, `quote_option_screen`, `quote_option_expiration_date` and `quote_option_volatility` found; `quote_option_strategy` and the quote-snapshot greeks were not located).
- All spread percentages, IVs and the SPY/stock prices in section 3 are guesses; replace with live quotes.
- Whether single-stock daily expiries exist on Moomoo: not found.
- Monthly expiry date of 20 Nov: inferred.
