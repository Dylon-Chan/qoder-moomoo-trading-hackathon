ISSUES

# 03 Short-premium and defined-risk spreads: report

Research only. Nothing was ordered, no Moomoo tool called, no repo touched. Simulated competition account, not investment advice. Today is 19 Nov 2026 (one search result said 18 Nov; the CONTEXT date is used).

Labels: [S] = I opened the page and read it. [SN] = seen only as a search-result summary, the page itself was 403/404/binary, so treat as unverified. [I] = inferred by me. [G] = guess. [NF] = looked, not found.

## 0. Verdict first

1. The whole slice is gated by one unknown that can kill it: the simulated order API documents only BUY and SELL, limit and market, no multi-leg, no SELL_SHORT [S, openapi.yaml, section 2]. Whether a SELL with no position opens a short option in the paper account is NOT DOCUMENTED. Probe it before any build (section 2).
2. The edge is real but small. 0DTE options are expensive versus realised moves, yet independent work finds the premium is not exploitable after costs [S, HKUST/Chong, below], and the best retail backtest I could open has Sharpe 0.64 [S, ORATS]. On six sessions this is noise-dominated.
3. If the probe passes, the only version worth running is a small, defined-risk SPY 0DTE iron condor (or one-sided credit spread) sized to the 0.25% risk limit, wing bought first, closed before 15:50 or only left to expire when both short strikes are comfortably OTM. It earns roughly 0.1% of equity on a win day.
4. Too dangerous: any naked short (strangle, straddle, naked put/call), any 0DTE short held into the close ITM on SPY/QQQ, 30-delta shorts with wide wings, selling premium over the 25 to 27 Nov gap unhedged. Too fee-heavy: nothing here is fee-heavy at 4+ lots (fees are 5 to 15% of credit); at 1 lot a four-leg condor loses about 15% to 23% of its credit to fees (section 5).

## 1. Evidence for the short-horizon variance risk premium

| Source | What it measured | Period | Result | Costs/tails | Label |
|---|---|---|---|---|---|
| FlashAlpha, "Are 0DTE Straddles Overpriced?" https://flashalpha.com/articles/are-0dte-straddles-overpriced-193-spy-sessions-data-study | 193 Wednesday SPY 0DTE sessions; 10:00 ET ATM straddle implied 1-sigma move vs 10:00 to 16:00 realised move | Jul 2022 to Apr 2026 | Median implied 0.72% vs median absolute realised 0.37%, ratio 0.589 (0.674 if fair). Close inside implied band 71.0% (68.3% if fair). Overpricing "real but modest". | Worst miss +8.72% vs 3.51% implied (about 2.5x). No P&L, no costs, no Sharpe on the public page. Author says use defined-risk sized for the worst case, not naked straddles. Vendor article. | S |
| HKUST Bizinsight on Chong (posted 18 Apr 2026) https://bm.hkust.edu.hk/bizinsight/2026/04/are-0dte-options-mispriced | Volatility-arbitrage strategies on 0DTE SPX options | 2020 to 2024 | Large risk premia exist because of rare large moves, but "0DTEs are expensive but do not appear to be mispriced" | Transaction costs and estimation risk make Sharpe ratios economically insignificant. No numbers on page. | S |
| IBIMA accepted paper, "Profitability of Selected 0DTE Index Options Strategies" https://ibima.org/accepted-paper/profitability-of-selected-0dte-index-options-strategies | SPX 0DTE iron condors, two variants, one-minute data | Past 12 months (dates not given) | Both variants profitable; implied vol overstated vs realised | No figures, no Sharpe, no costs in abstract | S (abstract only) |
| ORATS intraday backtester page https://orats.com/intraday-backtester | QQQ 0DTE iron condor, 20-delta shorts, 5-delta wings, entry 9:45 ET daily, stop checked each minute (example stop at 200% of credit) | Oct 2020 to present | 1,156 trades, 81% win rate, Sharpe 0.64 | Commission $0.65 per contract default; slippage as a percent of bid-ask width, percent not stated; fill filter bid-ask less than 5% of strike or 15% of mid. Max drawdown only in images. Vendor page. | S |
| Cboe, "Henry Schwartz's Zero-Day SPX Iron Condor Strategy" https://www.cboe.com/insights/posts/henry-schwartzs-zero-day-spx-iron-condor-strategy-a-deep-dive | Conference write-up, NOT a backtest | n/a | $10-wide SPX condor, about $1.00 credit mid-day, entry after volatility settles (example about 12:49 ET), avoid Fed days and big data days, hold to expiry or leave a 10-cent bid on shorts, no stops, size instead | No Sharpe, no win rate, no costs. Notes a naked SPX option needs about $650,000 margin. | S |
| Cboe, "0DTEs Decoded" (2 May 2025) https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact | Flow composition | to Apr 2025 | Retail about 50-60% of SPX 0DTE volume; over 95% of 0DTE trades are limited-risk (long options or spreads), about 4% naked shorts; market-maker net gamma hedging at most 0.2% of SPX daily liquidity; early-April 2025 spike took intraday vol to GFC-like levels | No seller P&L | S |
| Cboe 0DTE page https://www.cboe.com/tradable-products/0dte | Volume stats | n/a | 59% of SPX volume is 0DTE; iron condors named among most popular 0DTE strategies | none | S |
| ERN Part 1 https://earlyretirementnow.com/2016/09/28/passive-income-through-option-writing-part1/ | Cboe PUT index vs S&P 500, monthly | Jun 1986 to Jan 2016 | Sharpe 0.67 vs 0.47; CAGR 10.16% vs 9.85%; growth of $1: $16.42 vs $14.83 | Index data, no real costs. Page prints PUT volatility as 10.16% (likely typo). No drawdown. | S |
| Bondarenko on PUT/WPUT (indexologyblog page returned 403; numbers from search summary) | PUT (monthly ATM) vs WPUT (weekly ATM) vs S&P | 2006 to 2018 | Max drawdown WPUT 24.2%, PUT 32.7%, S&P 50.9%; Sharpe PUT 0.65 vs S&P 0.49 (2019 version); average gross premium 22.1% a year PUT, 37.1% WPUT | Index, not tradable | SN |
| ERN Parts 5 and 9, Spintwig backtests | SPY/SPX 5 to 10 delta short puts, 2 to 3 DTE | 2016 to 2021 | Reported Sharpe 1.71 (2018 to 2020) and 2.12 (2016 to 2021) for 5-delta 3x-leverage; author's live Sharpe about 4.0 | Pages returned 404, summary only. Author acknowledges hindsight margin and short sample with few large drawdowns. | SN |
| Dim, Eraker, Vilkov, "0DTEs: Trading, Gamma Risk and Volatility Propagation" (SSRN 4692190; SSRN page 403) | 0DTE gamma and volatility | 2024 paper | Reported: 0DTE has the largest VRP; open-interest gamma linked to lower intraday vol | No seller P&L figures in any summary I could read | SN |
| Bandi, Fusari, Reno, "0DTE Option Pricing" (JHU Carey page 403) | Pricing model, intraday 0DTE | 2 Jan 2014 to 11 May 2023 | Estimates 0DTE return and variance risk premia | numbers not seen | SN |
| Almeida, Freire, Hizmeri, "0DTE Asset Pricing" (PDF unreadable here) | ATM delta-hedged calls and straddles | draft May 2025 | Summary: average returns of ATM delta-hedged calls and straddles significantly negative, i.e. buyers pay a premium | not seen | SN |
| Beckmeyer, Branger, Gayda (SSRN 4404704) | Retail 0DTE traders | Jan 2021 to Feb 2023 | Retail lost about $184k a day on average, $358k a day after daily expiries began May 2022; about 60% of losses were transaction costs | summary only | SN |
| Tastylive studies (via secondary summaries; the tastylive pages I could open had no study text) | 20-delta shorts, $10 or $20 wings best; 30-delta with $30 wings negative mean P&L; $20 iron flies 78% win at 10% target vs 61% at 20% target; roughly 48% of condors that hit a 0.5x stop would have recovered by expiry | 2+ years | win rate about 90% for 20-delta condors (second hand) | no costs | SN |
| Cboe PUT factsheet PDF | not readable | | | | NF |
| BXM, BXMD, covered-call index stats | not opened | | | | NF |

Reading: sourced evidence says the premium is positive in raw terms but modest, concentrated in rare big-move days, and mostly spent on costs when traded naively. No source I could open reports a six-day-window result. Retail short-premium results are vendor-supplied.

## 2. Is a short leg even possible in the paper account?

- Sim place-order endpoint (sim_trade.input_order) in https://open.moomoo.com/openapi.yaml [S]: "simulated trading supports 1=buy, 2=sell only"; order_type 1=limit, 3=market; no time_in_force; no order_class or multi_leg_info; example symbol format US.AAPL261120C275000. The live trading_order_place tool does list SELL_SHORT, BUY_BACK and order_class MLEG with IronCondor etc. [S, https://open.moomoo.com/api/biz/mcp/tools], but the sim schema does not.
- sim_trade.max_buy_sell returns max_sell_short_qty and max_buy_back_qty [S], so a short-quantity concept exists for the sim account. Whether it applies to options: not documented.
- Handbook says margin trading and short selling are available, short margin 60% initial and 50% maintenance, but gives no option-specific margin formula [S, handbook sec 2]. The FAQ says multi-leg spreads are placed as separate leg orders [S].
- Moomoo's real-account option levels (Level 1 covered calls and cash-secured puts, 2 long options, 3 spreads, 4 naked) come from the Canada page via search and an educational article; the US page table was not readable [SN/S partial]. Not evidence about the paper account.
- Verdict: "naked short allowed in paper account": not documented. "SELL opens a short when flat": not documented. "Sim MLEG": not documented, schema says no.

Probe the parent can run safely, no order needed first: call sim_trade_max_buy_sell on a far OTM SPY put and read max_sell_short_qty and max_sell_qty. Then, if still unclear, one 1-lot limit SELL far from the market (cancel after), and read sim_trade_position_list. If a flat SELL is rejected, every short-premium candidate below is dead and only long-option structures remain.

## 3. Legging risk (separate single-leg orders, cycle takes minutes)

Rules (inferred from the mechanics, [I]):
- Entry order: BUY the long wing(s) first, confirm fill, then SELL the short strike. If the wing does not fill, nothing is at risk. If the wing fills and the short does not, you hold a long option worth a few cents to tens of cents; cancel the short after one cycle and either sell the wing back or keep it as a lottery ticket within the risk budget. Never place the short first.
- Exit order: BUY BACK the short first, then SELL the wing. Reverse order would leave a naked short.
- Fire both entry legs from the same script run, seconds apart, not one per 15-minute cycle. A 0DTE option's price can move materially in minutes.
- Limits: wing at the ask or ask plus one tick (marketable), short at the bid or mid minus a tick. Market orders on 5 to 10 cent wings can print bad fills. Matching only fills against real volume (traded volume times 20 must cover size) [S, handbook sec 7]; SPY is liquid enough at 1 to 10 lots, but a limit is not filled just because price touches.
- If one side of a condor fills fully and the other does not, you hold a one-sided credit spread. Decide in the script up front whether that is acceptable (it is a valid defined-risk position) or whether to flatten.
- Margin: with separate orders the sim may margin the short as naked until the wing is recognised. Unknown. Check sim_trade_cash_info after the wing and short fills.

## 4. Auto-exercise and holding to expiry

- Handbook [S]: all ITM options expiring that day are auto-exercised after the close; the underlying is bought or sold if funds allow, otherwise the system executes what it can and may force-liquidate. OTM expire worthless. Settled on the closing price.
- SPY/QQQ options are American-style, physically settled in shares (SPX is cash-settled; whether SPX is tradable in this account is not confirmed). A short SPY put finishing ITM means buying 100 SPY per contract, roughly $68,000 each at SPY near 680 [I, SPY level assumed]. Even a fully ITM spread pair is two exercises in the sim; if it processes them one at a time with insufficient funds, forced liquidation risk. At 10 lots one short leg is about $680,000 of stock against a $100,000 account.
- OCC convention: expiring equity/ETF options at least $0.01 ITM are auto-exercised [SN, broker pages via search].
- "Let it expire to skip exit fees" is true only if every leg is OTM at the close: exit fee is then $0. If any leg is ITM you get exercise, not a fee-free exit. The system rule "all positions flat by 15:50 ET" conflicts with holding to the close; if you want the fee saving you must add a carve-out. Last-10-minute gamma is the cost of the saving. Recommended: at 15:45, buy back any short leg whose strike is within 0.15% of spot or ITM; let legs that are further OTM expire. This is a design choice [G], not tested.

## 5. Fee drag (computed, handbook schedule [S, handbook sec 8])

Per order: commission = max($1.99, n x $0.65) when option price is above $0.10, or max($1.99, n x $0.15) at $0.10 or below, plus per contract $0.30 platform + $0.00279 activity + $0.015 regulatory. A 1-lot order costs $2.3078. The $1.99 minimum applies to commission only and stops binding at 4 contracts (above $0.10) or 14 contracts (at or below $0.10). At scale: $0.968 per contract above $0.10, $0.468 per contract at or below $0.10. The wing and the close of a nearly-dead short are cheap tiers.

Assumed SPY 0DTE condor prices are mine [I], not sourced. Scenario A: shorts 0.40 each, wings 0.10 each, credit 0.60 ($60 per lot). Script: /private/tmp/claude-502/-Users-cdg0001108-Documents-ws/d7645e1e-8d11-4460-881f-ec84c2026386/scratchpad/swarm/work03/fees.py

| Lots | Gross credit | Four-leg entry fees | Net if all expire OTM | Close both shorts at 0.05 (2 orders), wings expire | Close all 4 legs at 0.05 | Stop, close all 4 (shorts 1.00, wings 0.30) |
|---|---|---|---|---|---|---|
| 1 | $60 | $9.23 | $50.77 (85% kept) | $46.15 | $41.54 | exit fees $9.23 |
| 5 | $300 | $16.84 | $283.16 (94%) | $276.01 | $268.85 | exit fees $19.36 |
| 10 | $600 | $29.69 | $570.31 (95%) | $559.97 | $549.64 | exit fees $38.71 |

Scenario B (thin credit 0.40: shorts 0.25, wings 0.05): at 1 lot net $30.77 if expiring (77% kept), $21.54 if all four legs closed (54%); at 10 lots 93% and 87%.

Reading: fee drag is a real tax at 1 lot (15% to 46% of credit) and minor at 5+ lots. The binding constraint is not fees, it is the risk limit: at 0.25% of equity ($250) a $1-wide SPY condor with 0.40 credit has max loss $60 per lot, so about 4 lots; a $5-wide condor has max loss about $440 per lot, so under 1 lot. Narrow wings are forced by the budget. Entry at 4 lots in scenario A is about $14.3 in fees.

## 6. Holiday week, 19 to 27 Nov 2026

Sourced calendar:
- Thu 26 Nov NYSE closed; Fri 27 Nov closes 1:00 p.m. ET, 1:15 p.m. for eligible options [S, https://www.nyse.com/trade/hours-calendars].
- Wed 25 Nov 8:30 a.m. ET: BEA GDP (second estimate, Q3 2026) and Personal Income and Outlays (October 2026) [S, https://www.bea.gov/news/schedule/full]. Same day 2:00 p.m. Beige Book [S, https://www.federalreserve.gov/newsevents/2026-november.htm].
- Wed 18 Nov FOMC minutes (before the window) [S, same Fed page]; Fed H.4.1 and H.8 releases shift to Fri 27 Nov. No FOMC rate decision date in the window appears on the Fed's November page (Oct 27 to 28 meeting already happened).
- Monthly options expiry: third Friday of Nov 2026 is 20 Nov [I, calendar arithmetic].
- Nvidia: most sources say results on 17 Nov after the close, a few say 18 Nov; conflicting, not confirmed from the company page [SN]. Either way before the window.
- Jobless claims, durable goods, consumer confidence dates for the week: NF, not confirmed (claims normally shift to Wed 25 Nov because of the holiday, [G]).
- SPY/QQQ daily expirations Monday to Friday: Cboe-copyrighted doc and education pages via search [SN]. Confirm each day with quote_option_expiration_date. Notably there is no Thursday 26 Nov expiry.

Thanksgiving-week implied vs realised vol: measured evidence NF. What I found are opinion pieces: DailyFX 2019 says thin participation compresses volatility and the post-Thanksgiving week had above-average volatility in prior years; OptionPit says VIX should rise more than usual out of Thanksgiving week because options decay 24/7 but trade 5 days; E*TRADE says Thanksgiving-week losses are smaller than the typical down week; SentimenTrader says recent years less favourable [all SN, search summaries; OptionPit and DailyFX pages not opened]. None measures realised vs implied.

Theta over the holiday [I/G]: a 0DTE position has no overnight or weekend exposure, so weekend or holiday decay is irrelevant to it. It matters for 1DTE or longer, e.g. sold Wed 25 Nov expiring Fri 27 Nov, which spans a closed day. Realised variance only accrues on trading days, so a seller is paid for calendar time over a day with no trading in principle, but this is theory not a measured edge, and the overnight gap to Friday is a 3.5-hour half-day risk with thin liquidity. I would not rely on it. Fri 27 Nov 0DTE: only 3.25 hours of trading (open to 13:00; options to 13:15), so any rule keyed to 15:50 must be rescaled; simplest is to skip short premium on 27 Nov.

## 7. Behaviour under a risk-adjusted score on about six daily returns

Model [I], my own stdlib simulation, script at /private/tmp/claude-502/-Users-cdg0001108-Documents-ws/d7645e1e-8d11-4460-881f-ec84c2026386/scratchpad/swarm/work03/sim.py: daily trade, win = 0.6 to 1.0 of credit, loss = stop at a multiple of credit, fee 0.15 of credit per trade, 200,000 six-day paths.

| Win rate | Loss size | P(all 6 win) | P(6-day total below 0) | Median 6-day Sharpe (unannualised) | 5th percentile total |
|---|---|---|---|---|---|
| 81% (ORATS) | 2x credit | 28% | 32% | 0.17 | -4.5 credits |
| 81% | 1.5x credit | 28% | 32% | 0.30 | -3.0 |
| 90% | 2x credit | 53% | 11% | 4.60 | -1.8 |
| 90% | 4x credit | 53% | 47% | 4.60 | -5.8 |
| 75% | 2x credit | 18% | 47% | 0.12 | -4.8 |

Break-even win rate is about 77% at 2x loss and 0.8-credit average win. Reading:
- Good for Sharpe if the rare loss does not arrive: on all-win paths the numerator is positive and the denominator small (winners vary only by exit timing), so a six-day Sharpe can look excellent.
- Bad for both Sharpe and drawdown when one loss arrives: with six samples a single loss of 2x to 4x the credit is a large fraction of the total, inflates standard deviation, and can turn a positive total negative. With an 81% win rate a loss in six days is more likely than not (72%).
- It is negative skew with only six observations: the realised Sharpe says almost nothing about the true edge.
- Capping the tail: defined-risk wings only (max loss known and inside the 0.25% trade risk limit); no stops (polled stops overshoot and 48% of stopped condors recover [SN]); one condor a day, never stack; skip entries on days with the Nov 25 08:30 data until after 10:00 and skip 27 Nov; skip if the morning range already exceeds the implied move [G]; stop trading the sleeve for the rest of the window after one loss or at a 1% daily loss; never hold ITM into the close. Sleeve P&L ceiling is about +0.15% of equity per win day at 4 lots (derived from section 5), versus -0.24% on a full loss, so the sleeve cannot move the total much in either direction.

## 8. Ranked candidates (at most 5)

All five require the probe in section 2 to pass (short-open SELL accepted) and all use SPY unless stated.

### 1. SPY 0DTE narrow-wing iron condor, wings first
- Thesis: 0DTE implied volatility exceeds realised (realised/implied median about 0.59 on Wednesdays) so selling 20-delta strikes with $1 wings harvests a small premium with capped loss.
- Rules: on days with 0DTE listed, not 27 Nov, not within 10 minutes of a scheduled release. At 10:00 ET read quote_option_chain for the 0DTE expiry. Pick put short at delta closest to -0.20 and call short at +0.20 (inferred from ORATS/tastylive, 20-delta shorts best; entry 9:45 is the ORATS time, 10:00 is what FlashAlpha measured). Wings 1 strike further out ($1 on SPY). Require net credit at least 0.30 and entry fees at most 20% of gross credit. Lots = floor(0.0025 x equity / ((wing width - credit) x 100)); about 4 lots at $100k. BUY wings first, then SELL shorts. No stop. At 15:45, buy back any short within 0.15% of spot or ITM, then sell its wing; leave legs that are further OTM to expire. Kill: one loss day, or a 1% daily loss, ends the sleeve for the window.
- Evidence: FlashAlpha (S, SPY Wednesday sessions, 71% inside implied band, no costs); ORATS (S, QQQ, 20-delta/5-delta, 9:45, 81% win, Sharpe 0.64, $0.65 commission); Chong via HKUST (S, premium not exploitable net of costs); Cboe Schwartz (S, qualitative).
- Cost per round trip at 4 lots (scenario A, [I]): entry about $14.3, close 2 shorts at 0.05 about $7 more; 9 to 12% of the $240 gross credit.
- Feasibility: conditional on probe; separate legs; daily expiries to be confirmed; margin treatment unknown.
- Main failure mode: a trend or news day breaches a short strike in the poll gap; 5 to 10 cent wings fill poorly.
- Invalidates: SELL-open rejected; realised/implied above 1 for two sessions; entry credit below 0.30; a full-loss day.

### 2. SPY 0DTE one-sided credit spread (put credit spread or call credit spread), $1 wide
- Thesis: same premium, half the legs, so half the fee and half the legging exposure, with direction chosen by a deterministic rule.
- Rules: BUY wing, then SELL short at about 15 to 20 delta on the side away from the morning move (put side if SPY is above its open and VWAP at 10:00, else call side) [G on the direction filter]. Same sizing, same 15:45 rule. 
- Evidence: Dim/Eraker/Vilkov VRP largest in 0DTE (SN); PUT/WPUT premium Sharpe 0.65 (SN) and 0.67 (S, ERN Part 1); no 0DTE one-sided backtest found (NF).
- Cost: 2 legs about $7 entry at 4 lots, $3 to $7 exit.
- Feasibility: as 1, simpler. Main failure: directional run through the short; a gap cannot occur intraday, but a V-reversal can. Invalidates: as 1.

### 3. SPY 0DTE iron butterfly, $2 wings
- Thesis: ATM shorts collect the most premium; tastylive-type results favour a small profit target.
- Rules: BUY the two wings first, SELL ATM call and put at 10:30; take profit at 10% of max credit by limit, else close at 15:45; max loss per lot about $2 minus credit (about $120 to $140 per lot) so 1 to 2 lots under the $250 limit.
- Evidence: tastylive iron fly 78% win at a 10% target vs 61% at 20% (SN, SPX $20 wings, secondary summary). 
- Cost: about $2.31 per order at 1 lot, fee drag 15%+; pin risk.
- Failure: ATM shorts have maximum gamma, a 0.3% move already reaches the wing.
- Ranks third because fees are large at the size the risk limit allows and evidence is secondhand.

### 4. SPY 1DTE 5-delta put credit spread held overnight (skip over the 25 to 27 Nov gap)
- Thesis: far OTM put premium is rich; ERN/Spintwig report high Sharpe for 5-delta 2 to 3 DTE puts.
- Rules: Mon 23 Nov and Tue 24 Nov only, enter 15:30, BUY wing $2 below the short, SELL 5-delta short, close next session by 11:00 or at 50% of credit; no Wednesday entries (expiry would fall after the 26 Nov closure).
- Evidence: ERN Parts 5 and 9 (SN only, both pages 404; naked puts, hindsight margin). Overnight gap risk is not in the 0DTE evidence; none sourced for a defined-risk overnight spread (NF).
- Feasibility: holds across the close, conflicts with the flat-by-15:50 rule, so needs a rule change. Credit at 5 delta is only a few cents; fees are large relative to credit. Likely not worth it. Ranked 4 because it has more independent evidence than 5, but it is probably net negative after fees [I].

### 5. Cash-secured put or covered call on a held ETF (single leg)
- Thesis: one-leg premium harvest with the lowest legging risk.
- Rules: only if shares are already held in the book; sell 1 near-dated call at about 20 delta against 100 shares; otherwise a cash-secured put sized to cash. 
- Evidence: Cboe PUT index Sharpe 0.67 vs 0.47 over 30 years (S, ERN Part 1); BXM/BXMD not opened (NF).
- Feasibility: capital heavy at about $68,000 per SPY lot, which is 68% of equity against the 15% position limit; not tradable at the current limits. Whether SELL against held shares counts as covered in the sim: not documented. Poor fit; the premium over six sessions is a few tenths of a percent, below the noise.

## 9. Too dangerous or too fee-heavy
- Naked short strangle, straddle, put or call, or an unhedged short leg after a failed wing fill: dangerous. The sim has no stop orders, polled stops overshoot, margin formula undocumented, short ITM SPY exercise is $68k per contract. Cboe notes a naked SPX option needs about $650,000 margin [S]. FlashAlpha's worst case was 2.5x implied [S].
- Short strangle "with a wing" is just the condor in candidate 1; keep only that form.
- 30-delta shorts with $30 wide wings: negative mean P&L in the tastylive summary [SN]; also unaffordable under the risk limit.
- Anything held through 25 to 27 Nov for theta: gap and liquidity risk, no sourced edge.
- Fee-heavy: 1-lot four-leg trades (fees 15% to 46% of credit); closing all four legs every day when two cheap-tier shorts would do; 1-lot iron butterflies.
- 0DTE on 27 Nov (3.25 hours of trading): skip.

## 10. What I could not confirm
- Whether the sim accepts a flat SELL as an option short-open, option margin formula, MLEG in the sim, SPX tradability: not documented.
- Dim/Eraker/Vilkov, Bandi/Fusari/Reno, Almeida et al., Beckmeyer et al. full texts: not read (403 or unreadable PDF); only search summaries.
- Tastylive study tables, ERN Parts 5 and 9, Bondarenko drawdown numbers: search summaries only.
- Measured Thanksgiving-week implied vs realised vol, jobless claims/durable goods/consumer confidence dates: not found.
- SPY/QQQ listing of a 27 Nov expiry: not confirmed; check quote_option_expiration_date.
- Typical SPY 0DTE condor prices used in the fee tables are my assumption.
