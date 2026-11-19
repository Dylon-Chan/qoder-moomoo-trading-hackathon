ISSUES

# 08 Skeptic report: attacking the eight leading candidates

Research only. No Moomoo tool called, no order placed, no repo file edited, the seven reports untouched. Simulated competition account, not investment advice.

Method: I re-opened the primary sources (papers, vendor pages, the Moomoo tool catalogue and openapi.yaml, BEA, FRED, SqueezeMetrics CSV, Yahoo daily bars) and pulled one public delayed SPY option chain to replace the guessed prices in reports 02, 03 and 07. Scripts and raw files are in /private/tmp/claude-502/-Users-cdg0001108-Documents-ws/d7645e1e-8d11-4460-881f-ec84c2026386/scratchpad/skeptic/ (an.py, be.py, bs.py, gex.py, ic.py, icsim.py, st.py; cboe/*.json).

Stamp on every market-data number below: Cboe delayed-quote feed (https://cdn-api.cboe.com/api/global/delayed_quotes/options/SPY.json), snapshot 2026-11-18 16:43 UTC = 11:43 ET, one snapshot, SPY 728.37 (-0.56% on the day), VIX about 25 (FRED VIXCLS 25.46 on 17 Nov). It is mid-session, not 09:45 or 15:30, and in an elevated-vol regime. Treat as a bound, not a typical day. Stocks: same feed, 11:35 to 11:55 ET.

## 0. Verdicts (one line each, then detail)

| | Candidate | Verdict | Strongest reason | Evidence URL |
|---|---|---|---|---|
| A | Noise-area SPY momentum, HH:00/HH:30 | BUILD (conditional, shadow the first session) | Only candidate with a scriptable, published rule on the same bar data; but net edge per trade at the 15% cap is about +1 bp, so it is a design-score item, not a P&L item (the 3.6 vs 2.1 bps per-trade gap inside the paper is unresolved) | https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content |
| B | GEX sign gate on Leg 2 | DROP | The SPY-only proxy is unvalidated and unlikely to discriminate: on the one snapshot I have it is strongly negative (put OI 1.8x call OI) while the vendor's SPX series is positive on the same week and 91% of days since 2011; the paper's own series is negative 48% of days. Table 7 itself is real | https://www3.nd.edu/~zda/intramom.pdf (Table 7 is real) and https://squeezemetrics.com/monitor/static/DIX.csv |
| C | Long 0.70d / ATM 1DTE SPY option instead of shares | DROP | Real premium $528 to $914 per contract against a Leg 2 stock stop loss of $45 (15% x 0.3%); the cap protects against a loss that the shares never had | Cboe chain above; https://open.moomoo.com/openapi.yaml |
| D | SPY 0DTE iron condor, 20d shorts, $1 wings | DROP | Real $1-wing credit is $0.31 not $0.60; 4 lots exceed the 0.25% limit; evidence cited (ORATS 0.64) is for 5-delta wings with a stop; needs undocumented sell-to-open | https://orats.com/intraday-backtester |
| E | SPY beta hedge for ORB basket | DROP | The ORB paper itself reports beta 0.00 to -0.01 for the strategy, so there is no net beta to hedge; the hedge needs a SPY short that is unresolved | https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content |
| F | Long SPY/QQQ on Wed 25 Nov | SHADOW | Close-to-close worry is wrong (SPY open-to-close equals close-to-close), but the size is 0.2%, t about 1 since 2005, and it is not the 0.39% / 0.604% quoted | https://hulltactical.com/?p=1777 |
| G | Long ATM option on post-earnings ORB gappers | DROP | Mid-session ATM spreads on post-earnings mid-caps are 11% to 33% of mid (TGT, TJX, LOW), only mega-caps are tight; the stock leg already trades the signal | Cboe stock chains above |
| H | Expected-move "range already spent" gate | SHADOW | Field is real and documented, but a gate that skips the biggest early movers cuts the right tail of a 44%-hit-rate breakout strategy; no evidence it helps | https://open.moomoo.com/api/biz/mcp/tools |

## 1. Candidate A: noise-area intraday momentum on SPY shares

Re-opened: the paper (v3 Feb 2025), text extracted locally.

Confirmed at source:
- Table 2 (1x, band + VWAP stop, 100% size): total 380%, IRR 9.7%, vol 7.7%, Sharpe 1.24, hit ratio 43% (daily), MDD 12%, beta -0.03. Table A1: skew +1.29, worst day -4.8%. Vol-targeted version: 1,985%, 19.6%, 14.3%, Sharpe 1.33, MDD 25%, beta -0.07. Buy and hold Sharpe 0.45, MDD 56%.
- Table 4: 7,668 trades, 1.8 per day, trade hit ratio 37%, $0.09 per share per trade. Q23: SPY averaged $247 (2007-2024), recent seven years $0.18 per share.
- Costs: $0.0035 commission plus $0.001 slippage per share (slippage measured on over 1,000 live orders, over $50m).
- Q24: 2024 +32.2%, 2025 January -1.2%, on the authors' own tracker. The table does not label its sizing; the magnitudes (2018 +61%, 2008 +63%) suggest the vol-targeted version (inference).
- Section 4.1: Sharpe about 1.50 for VIX above 6 (that is all days) and about 3.50 above 40; the section states that unless noted its tests use the vol-targeted version.
- Q15: with an I-Star impact model Sharpe 1.33 falls to 1.17 (vol-targeted). Report 02 is right.
- Independent replication: a web search found none (the authors' own site, SFI, CXO summary only). The strategy is in-sample, authors are commercial (Concretum). Annual results in the Q24 table are lumpy: 2008 +63%, 2018 +61%, 2016 -12.8%, 2017 -6.9% (vol-targeted). Much of the Sharpe is high-vol years. Current VIX of about 25 is in the favourable zone, which is the one point for it.

Attack on the per-trade edge (found a discrepancy in report 06):
- Report 06 converts $0.09 on $247 to 3.6 bps per trade (4.7 bps for $0.18 on about $384, my recomputed 2018-2024 average SPY close; the report guessed $400).
- That does not reconcile with the paper's own headline (an inconsistency inside the source that I could not resolve). 9.7% IRR over 1.8 trades per day x 252 is 2.1 bps per trade; 380% total over 7,668 trades is 2.05 bps in log terms. A 3.6 bps edge at 1.8 trades a day would be a 16% annual return at 1x, not 9.7%. I could not resolve why (partial-notional trades or averaging of $/share are possible). Use 2.0 to 2.1 bps as the conservative net-of-paper-cost figure; the true figure is somewhere between that and 3.6 bps.
- Under our fees ($1.98 round trip plus $0.000166 per share sold; 1.32 bps at $15,000, 0.5 bps at $40,000) and about 0.3 bps of spread and slippage: net edge is roughly +1 bp at the 15% position limit (about $1.4 per trade) and +1.7 bps at $40,000 (about $7 per trade). Shadowing 20 Nov leaves three live sessions (23, 24, 25; 27 Nov is a half day), about 5 trades at 1.8 a day: roughly $7 to $35 at the lower edge estimate, up to about $20 to $100 at the paper's 3.6 bps, against a daily SD of about $73 at 15%. Report 06's $40 to $55 (15%) and $130 to $190 (40%) assume 11 trades and the 3.6 to 4.7 bps edge, so they are up to 2x too high on edge and the trade count includes sessions that will not be traded.
- Fill realism: the paper trades at the HH:00 and HH:30 bar close on one-minute data. The schedules file (/Users/cdg0001108/Documents/ws/qoder-moomoo-trading-hackathon/schedules/schedules.json) fires entries at :00/:15/:30/:45 with a 13-minute timeout, so an order lands several minutes after the bar. Mean cost of that lag is small for a drift-following rule (3 bps spread over hours), but the variance is not (5-minute SPY SD about 10 to 18 bps at VIX 25). SPY spread is $0.01, so market orders are fine.
- Build risk: BIG finding. The existing entry crons stop at 13:45 (cron "0,15,30,45 12-13"), then only the watchdog and the 15:30 spy_close cycle exist. Paper Q18 says the trend "resumes strongly from 14:00 until market close". Noise-area entries and the HH:30 VWAP/band exit checks at 14:00, 14:30, 15:00 need new schedule entries and a new entry window in config/limits.json (entry_windows_et has only orb and spy_close). Data is fine: quote_history_kline ktype 7 with num 370 is the call the signal-rules skill already uses for 14 sessions of 15-minute bars (SKILL.md, opening_volume_history). Closes at HH:00 and HH:30 are the 15-minute bar closes; VWAP from 15-minute bars is an approximation of the paper's.
- Shorts: half the signals are short SPY. docs/open-questions.md lists "does a sell with no position open a short" as unresolved. If rejected, A is long-only and its net expected value is about zero.
- Double count with Leg 2: yes. Leg 2 (config/strategy.json spy_close: both returns same sign, stop 0.3%, entry 15:30 to 15:40) trades the same ticker, same direction on trend days, in the same window. Per-ticker cap 40% is not binding (15% + 15% = 30%), but the design cap is 15% per position. Required: one SPY position manager. At 15:30 if A holds in the Leg 2 direction, Leg 2 does not add; if A holds the opposite side, flatten A and skip Leg 2.
- Daily loss: at 15% size the strategy's SD is about 0.07% of equity per day, far inside the 1% stop and the 4% kill switch.
- Verdict BUILD, with conditions: SPY only; size at or below the 15% limit; orders only after one shadow session (20 Nov) confirms bars and timing; netting with Leg 2; skip 27 Nov; long-only if the short probe fails; invalidation: two consecutive losing days or fee plus slippage above half the gross win per trade. Value is the documented thesis and risk design (30% rubric), not P&L.

## 2. Candidate B: dealer-gamma sign gate on Leg 2

Table 7 is real (re-opened https://www3.nd.edu/~zda/intramom.pdf, extracted text): NGE(t-1) >= 0: slope 0.82 (t 1.03), R-squared 0.05; NGE(t-1) < 0: slope 6.63 (t 4.78), R-squared 3.58; coefficients multiplied by 100; 2,930 negative and 3,158 positive days, 1996 to May 2020. NGE is built from all open interest in S&P 500 index options (OptionMetrics, then SqueezeMetrics from 2018), assuming customers sell calls and buy puts. Abstract Sharpe 0.87 to 1.73 is across 60-plus futures, asset-class level.

Attack, using data:
1. SPY-only chain, paper's sign convention (calls +gamma x OI, puts -gamma x OI), from the Cboe feed: call gamma-OI 2.05m vs put 5.51m, call/put 0.37; put OI 12.0m vs call OI 6.7m. NGE about -$18bn per 1%, negative in every expiry bucket (0DTE, 7 days, 30 days). My spot-shift test (gex.py) turns it positive only about 3% above spot. That is one snapshot after a 2.7% to 3.7% pullback (SPX 7,619 on 11 Nov to 7,340 on 17 Nov in the FRED and SqueezeMetrics files), so it would have been positive on 11 Nov levels. I therefore do not claim "negative every day". What the snapshot does show is that the SPY-only series is dominated by hedging put open interest, so its sign tracks distance from a spot level rather than dealer inventory.
2. The proxy is unvalidated against the benchmark. SqueezeMetrics SPX GEX (https://squeezemetrics.com/monitor/static/DIX.csv, 3,911 days, 2011 to 17 Nov 2026) is negative on only 8.9% of days; by year 2022 41%, 2023 9%, 2024 0.4%, 2025 3.6%, 2026 4.1%. On 17 Nov 2026 it is +$1.19bn while my SPY-only proxy is strongly negative on 18 Nov (adjacent days, not the same day). The paper's own series is negative on 48% of days (2,930 of 6,088), nothing like the vendor's 9%. The SPY-only share of negative days is unknown; I have only one snapshot. A gate whose negative share could be near 0% or near 100% depending on convention (vendor-like convention would halve size on about 96% of recent days) is not a usable gate, and I cannot show it discriminates. That answers "would it just halve size every day": under a vendor-like convention yes; under the paper's convention on a SPY chain, plausibly never.
3. Open interest is once a day (prior close), which matches the paper's NGE(t-1) timing, so staleness is not the problem; the product (SPY vs SPX, no signed inventory) is. Barbon-Buraschi (stated in report 05) says the effect is weakest in the most liquid underlyings and needs signed inventory.
4. Edge arithmetic: 6.6 bps per +1% rest-of-day move on negative days; on a typical 0.3% day about 2 bps, against a 1.3 bps fee at $15,000. Leg 2 is already "close to noise" per docs/strategy.md.
5. Build risk is low (one screener call) but it returns nothing.
Verdict DROP as a gate. Logging the SPY sign alongside the vendor series is a shadow-only item (section 11, item 3), consistent with this verdict.

## 3. Candidate C: express SPY signals with a long option

Break-even re-priced against the real chain (be.py, bs.py). SPY 728.37, IV 28% to 34%, not report 02's guessed 700 and 16%:
- Real spreads are 0.4% to 0.8% of mid on ATM and 0.70-delta SPY options for 0DTE to 1DTE (ATM 18 Nov 0DTE call 2.57/2.58; 0.70d 1DTE call 9.09/9.14; 0.70d 20 Nov call 12.06/12.14). Report 02 assumed 1% to 2%. The assumption was too pessimistic on spread and too optimistic on premium.
- Premium: ATM 0DTE call $258, ATM 1DTE call $528, 0.70d 1DTE call $914, 0.70d 20 Nov call $1,214. Report 02's $692 and report 07's "$1.9 to $2.5 per share" 1DTE contract ($190 to $250 and a $250 sleeve) are wrong for this regime by 2x to 4x. Report 07 used SPY 600 to 700 and IV 12% to 16% in its rule of thumb.
- Break-even (fees $4.62 round trip, full spread, BS decay at the quoted IV, calendar and trading-time clocks): 3-hour hold 1DTE 0.70d 7.0 to 15.9 bps, ATM 1DTE 9.1 to 22.1 bps, 0.70d 0DTE 16 bps, ATM 0DTE 27 bps. Report 02's 9 to 23 bps range survives; the clock choice matters (theta is front-loaded in trading hours) and I cannot say which is right without live quotes at two times. A 20-minute 15:30 to 15:50 hold costs 2.4 to 4.8 bps.
- Against the edge: noise-area net edge about 2 bps; Leg 2 about 2 bps typical (6.6 bps per 1% on negative-gamma days only). Option break-even exceeds the edge on both. On Leg 2 specifically the shares cost 1.3 bps at $15,000; the option costs 2.4 to 4.8 bps of a notional that is 3.4x larger ($50k delta for the 0.70d contract), so it is worse per unit of signal.
- Does a capped loss help? No. The Leg 2 shares position's planned loss is 0.3% x 15% x $100,000 = $45. Read from code: strategy.json spy_close stop_pct 0.003; risk_check.py lines 68-70 size qty as the minimum of by_risk (0.25% of equity / stop distance, which would be 83% of equity), by_position (15%) and by_exposure, so the 15% cap binds and the planned loss is $45, not $250. Against the $250 per-trade budget the premiums are still 1.0x (ATM 0DTE) to 3.7x (0.70d 1DTE). The 0.70d 1DTE premium at risk is $914 (20x), the ATM 1DTE $528 (12x). A 20-minute SPY SD is about 0.15% to 0.2%, so a stop overshoot on shares is a few dollars; the option cap never binds before a 15:50 flatten, and the premium is far larger than any loss the shares could suffer. The 0.25% per-trade limit ($250) cannot fund any 1DTE contract; only ATM 0DTE ($258) is marginal.
- Fees: $2.31 per 1-lot order against $0.99 for shares.
Verdict DROP. Report 07's rank-2 card ("SPY leg as long 1DTE option") should not be built.

## 4. Candidate D: SPY 0DTE iron condor

Real $1-wing structure at 11:43 ET, 20-delta shorts (ic.py):
- 0DTE: short 723 put 0.73 bid, long 722 put 0.59 ask, short 733 call 0.66 bid, long 734 call 0.49 ask. Natural credit $0.31 (mid 0.33). Next-day 19 Nov: 0.34; 20 Nov: 0.33. Wing deltas are 0.16 to 0.17, not 5-delta: a $1 wing is nearly as close as the short. Report 03's scenario A (shorts 0.40, wings 0.10, credit 0.60) is not possible with $1 wings.
- At 4 lots: gross natural credit $124, entry fees $15.49 (four orders, 12.5% of credit), max loss per side $276 plus fees. That breaches the 0.25% ($250) per-trade limit; 3 lots is the compliant size ($93 credit).
- Evidence mismatch: the ORATS Sharpe 0.64 and 81% win rate (https://orats.com/intraday-backtester, re-opened) is a QQQ condor with 5-delta wings, entry 9:45, and a stop at 200% of credit. Report 03 proposes $1 wings and no stop. Different payoff. FlashAlpha (re-opened): 193 Wednesdays 2022 to 2026, 10:00 implied 0.72% vs realised 0.37%, median ratio 0.589 (the page does not explain why that differs from 0.37/0.72 = 0.51), no P&L or costs, written by a vendor employee. HKUST/Chong "not exploitable after costs" was not re-opened by me.
- Outcome model (icsim.py, my own, held to expiry, normal and fat-tailed, 4 lots, which is above the compliant 3 lots, six trading days although report 03 skips 27 Nov, entry fees only, strikes from the 11:43 snapshot; scale dollars by 0.75 for 3 lots): if realised/implied is 0.59, EV about +$59 to +$70 per day; 0.71 (the one-year index figure I reproduced from FRED: mean absolute move 0.648% vs a VIX straddle of 0.913%), EV +$28 to +$51; 1.0, EV about -$36 to +$2. Six-day P(total < 0): 10% to 15% at 0.59; 19% to 32% at 0.71; 48% to 69% at 1.0. Fifth percentile six-day total -$149 to -$549 at 0.59 to 0.71, -$686 to -$949 at 1.0. P(full loss on a day) 8% to 16% at 0.59 to 0.71. Sleeve EV is 0.03% to 0.07% of equity per day against a worst day of -0.29%.
- Legging: a bought wing and sold short on the same side are nearly delta-matched (0.17 vs 0.205), so a few minutes of drift moves the spread by pennies; the real legging risk is a non-fill, which leaves a $0.58 long option per lot ($232 at 4 lots) to sell back, about $25 to $50 of damage. Moderate, not catastrophic.
- Auto-exercise and pin: SPY options are American style and physically settled (report 01 section 5). A $1-wide spread with both legs ITM is two exercises; at 4 lots the short put alone is a $291k stock purchase against a $100,000 account, so ordering of exercise processing matters. The report's 15:45 buy-back rule is necessary, and near-ATM 15:45 exits pay the widest spreads.
- Sell-to-open: confirmed undocumented. openapi.yaml line 34898: "simulated trading supports 1=buy, 2=sell only"; max_sell_short_qty exists on the sim max_buy_sell call. Whether a plain sell opens a short is unresolved (reports 01 and 03, and docs/open-questions.md for stocks).
- Interaction: report 07 recommends zero short premium in every state (Goetzmann et al.; one tail day wipes a six-day record). I agree.
Verdict DROP.

## 5. Candidate E: SPY-share beta hedge

- The hedge needs a SPY short when the basket is long, and whether the paper account accepts a sell-to-open is unresolved (docs/open-questions.md). Beta is also estimated from only 15 daily bars (the skill's fetch), so any beta is noise. Report 06's 25% variance cut rests on an assumed same-direction basket with guessed 3% idiosyncratic vol [G]. On evidence: the ORB paper (SFI 24-98, re-opened) reports a regression beta of 0.00 (ORB+RelVol), -0.01 (15-minute ORB+RelVol) and 0.01 (base) with alpha 36%; that shows no average market exposure over 2016-2023, not that a given day's basket is flat, so it weakens the premise without disproving it.
- If shorts are rejected, Leg 1 is long-only and has beta, but the hedge cannot be placed. If shorts work, the basket is two-sided and net beta is small on average. Either branch leaves little for a hedge to do; report 07 itself calls it marginal.
- Interaction: SPY would have three users (Leg 2, A, hedge) under one 15% cap.
Verdict DROP. (If kept in the doc, as a shadow variance comparison.)

## 6. Candidate F: long SPY/QQQ on Wed 25 Nov

Re-opened https://hulltactical.com/?p=1777: "Since 1950, the day before Thanksgiving, has averaged a 0.39% return", 0.604% last twenty years, day-after -0.147%. It uses S&P 500 index daily returns from Yahoo, which implies close-to-close; no sample size, no test, "small sample", author says it could fade. The page is internally inconsistent (0.030% vs 0.038% unconditional).

My reproduction (Yahoo chart API daily bars, unadjusted, inline script not saved; raw data in spy_y.json and gspc.json in the skeptic folder):
- ^GSPC 1951-2025 (Yahoo series starts 16 Jan 1950; my loop starts a year after the first bar), n = 75: mean 0.32%, median 0.29%, t 3.35 (ex-2008 0.28%). Does not match 0.39%. Last 20 years (2006-2025): 0.24%, median 0.24%, t 0.97. Does not match 0.604%. Since 2005 (n = 21): 0.24%, t 1.04. Last 10 years: 0.21%, SD 0.34%, t 1.95.
- SPY 1994-2025 (series starts 29 Jan 1993), n = 32: close-to-close 0.20% (median 0.25%, t 0.97) and open-to-close 0.22% (median 0.11%). So the "intraday-only hold misses the overnight" worry in report 04 is wrong: SPY's overnight gap on that day averaged about 0. Excluding 2008: 0.08% close-to-close, 0.05% open-to-close. The effect in the SPY era is one big day plus noise.
- The 25 Nov 08:30 release is real (BEA https://www.bea.gov/news/schedule: GDP second estimate and Personal Income and Outlays both at 8:30 on 25 Nov; the page does not state a time zone). The macro reaction is already in the 09:30 open, so entry at 09:45 or later sees the post-release price; effect size from 09:45 to 15:45 is unmeasured (no intraday history).
- Cost: $2 round trip, trivial. Expected gain at $15,000: about $30; SD $50 to $170.
Verdict SHADOW: log SPY 09:45-to-15:45 on 25 Nov. If wanted as a trade, it is a calendar tilt with t of about 1; do not present it as an edge. Its overlap with A and Leg 2 on 25 Nov has to be netted anyway.

## 7. Candidate G: long ATM option on post-earnings gappers

Cboe delayed feed, stocks, 11:35 to 11:55 ET on 18 Nov (pre-earnings or mid-session; not 09:45 on the morning after, which is wider):
- Apparent pre-market reporters on 18 Nov: TGT +5.7% on the day (opened +0.9%; a search result citing Target's investor page gives a call at 8:00 ET on 18 Nov, so confirmed), TJX +10.3% (opened +5.5%) and LOW -0.2% (opened -4.0%). The TJX and LOW report dates are inferred from the gaps and iv30 drops; the search found Lowe's date tentative and TJX unconfirmed. ATM weeklies: TGT 20 Nov 26%, 27 Nov 12% to 15%; TJX 20 Nov 11.5% to 13.3%, 27 Nov 12% to 13%; LOW 20 Nov 26% to 33%, 27 Nov 9% to 13%. iv30 fell 27%, 21% and 11% relative on the day (TGT, TJX, LOW).
- Reported 17 Nov after the close: NVDA ATM spreads 1.2% to 2.4%, iv30 -17.9%. Mega-caps are tight; mid-caps are not.
- Upcoming names before their events: INTU weekly 27.7%, ROST 16% to 19%, ADI 20% to 23%, DE 40% to 48% (20 Nov weekly), WMT 6%, DELL 2% to 6%.
- A 13% spread on a 0.70-delta single-name option is about 19% of premium to cross, about 40 bps of underlying; report 02 puts the ORB per-trade edge at about 11 bps. Report 04's gate (spread at most 8% of mid) would reject all of TGT, TJX, LOW, INTU, ROST, ADI, DE, leaving mega-caps (WMT, DELL, NVDA type) which rarely produce an ORB signal inside the window. Premium of $450 to $700 also exceeds the 0.25% budget. The ORB leg already trades the stock.
- Dell: report 04's 24 Nov after close is aggregator-only; a third-party calendar (Arincen, via search) also says 24 Nov after close; no Dell IR page found. The Dell weekly chain looks odd (20 Nov expiry IV 130%, straddle 8% of spot) and I cannot explain it; treat the date as unconfirmed.
Verdict DROP.

## 8. Candidate H: expected-move gate

- The field exists: quote_option_screen, chain.expect_move, "Expected move (percentage)", requires field_filter chain.expect_move=1 (https://open.moomoo.com/api/biz/mcp/tools, re-opened); is_first_expiry_after_earnings is "first expiry within 30 days after earnings", not just "next". Definition of the move is undocumented.
- Realised vs implied: I reproduced FRED (SP500, VIXCLS, 17 Nov 2025 to 16 Nov 2026, n = 250): mean absolute move 0.648%, VIX straddle 0.913% (report: 0.911%), ratio 0.71, days with move above 1.0 x implied SD 15.2% (report: 16.0%). Close-to-close and 30-day VIX, so it says little about an intraday range.
- Attack: the gate skips breakouts after 60% of the expected move is spent, i.e. the biggest early movers. The ORB paper's edge is a 44% hit-rate strategy with large winners (average trade +0.38R above 30x relative volume), and the BtM paper finds Sharpe rises with volatility. Skipping trend days cuts the right tail. No source tests it; threshold is a guess.
- Cost: no orders, one screener call per candidate, extra calls against the 100-per-minute limit.
Verdict SHADOW: log would-have-skipped and outcomes.

## 9. Interaction with Leg 1, Leg 2 and the limits

- Per-ticker 40%, position 15%, gross 100%, 8 open positions, 60 orders a day (config/limits.json): A is compatible with all, if netted with Leg 2.
- The risk_per_trade 0.25% and the 0.3% stop on Leg 2 mean the SPY leg's planned loss is $45 (0.045% of equity), not 0.25%. Report 07 section 12.2 and the brief assume 0.25%.
- Options (C, D, G) do not fit the 0.25% per-trade budget at real current premiums, and the repo's strategy.md says "No options".
- Cron gap (noted in section 1) is the main hidden build item.

## 10. Ledgers

### 10.1 Confirmed at source by me
- BtM paper: Tables 2, 4, A1; Q15, Q18, Q22, Q23, Q24; section 4.1; costs. (Section 1.)
- Baltussen-Da-Lammers-Martens Table 7 numbers, NGE definition, 2930/3158, sample, Sharpe 0.87 to 1.73 wording.
- ORB paper (SFI 24-98) beta and alpha table; 15-minute Sharpe 1.43.
- FlashAlpha 193 Wednesdays figures; ORATS condor parameters.
- Moomoo tool catalogue: chain.expect_move, is_first_expiry_after_earnings, iv_rank; openapi.yaml "simulated trading supports 1=buy, 2=sell only".
- BEA: 25 Nov 08:30 GDP second estimate and Personal Income and Outlays. Hull Tactical page text. CXO Thanksgiving page (74 observations, paywalled).
- FRED realised/implied numbers; SPY daily bars average $247 for 2007-2024.
- SPY lists expiries every weekday (chain shows 18, 19, 20, 23, 24, 25, 27 Nov; no 26 Nov). Third Friday 20 Nov monthly: 20 Nov carries large OI (put OI 31,600 at the 728 strike).

### 10.2 Found wrong or misleading
1. Report 06 and 02: per-trade edge 3.6 to 4.7 bps does not reconcile with the paper's own IRR and trade count (about 2.1 bps); unresolved inside the source. Net dollar edge in 06 is up to 2x too high, and its 11-trade count includes a shadow day.
2. Report 02 and 07: SPY 700 or 600-700 and IV 16% or 12%-16%. Actual SPY 728.37, IV 28% to 34%. Premiums, sleeve budgets ($250 to $350 for a 1DTE contract at $1.9 to $2.5) and the "fits the budget" statements do not hold. Spreads are 0.4% to 0.8%, not 1% to 3%.
3. Report 03: $1-wing condor credit 0.60 (actual 0.31 to 0.34); "about 4 lots" at 0.25% (4 lots breaches); ORATS evidence is 5-delta wings with a 200% stop.
4. Report 04: SPY/QQQ M/W/F weeklies (they are daily); "intraday capture unknown" (resolved: about equal); Hull 0.39% and 0.604% (reproduced 0.32% and 0.24%; page itself inconsistent).
5. Report 05: SPY about 741 (SPY was 728.37); the SPY-only GEX sign is unvalidated and disagrees with the vendor series (section 2); Candidate 2's 60% threshold is unsupported.
6. Report 07: "ATM SPY 1DTE $1.88 to $2.93" (about $5.3 at current IV); the SPY-leg-as-option card (12.2).
7. Minor: report 05's 16.0% vs my 15.2% and 0.911% vs 0.913%.

### 10.3 Not re-opened (do not treat as confirmed)
HKUST/Chong, Cboe 0DTE posts and the 2025 hedging 0.2% figure, the Substack "72% of crush at the open", Gao-Xing-Zhang 3.34%, Martineau, Nagel, Pan-Poteshman, Johnson-So, Cremers-Weinbaum, Xing-Zhang-Zhao, tastylive, ERN/Spintwig, NY Fed 2026 post, Falken, Lou-Polk-Skouras, Beckmeyer (three reports give different loss figures: $184k/$358k, $241k/$350k, $70m; these are different versions of the paper, I did not reconcile), Bogousslavsky-Muravyev, Almeida, Goetzmann et al., Brown-Harlow-Starks, Boyle-Shapira, MacLean-Thorp-Ziemba, Dell/Autodesk/Workday/Deere earnings dates (aggregators only), PMI/consumer confidence dates, jobless claims date.

## 11. My ranked top three for 20, 23, 24, 25, 27 Nov

1. Candidate A as a single SPY position manager netted with Leg 2, built with the cron gap fixed (entries at 14:00, 14:30, 15:00 added), shadow on 20 Nov, orders from 23 Nov at no more than the 15% position limit, skipped on 27 Nov. Not a P&L bet (about +1 bp per trade net); it gives a published rule, a defined invalidation and a netting design for the 30% rubric.
2. The lock-in and stand-down ladder with an honest risk report (report 07 sections 10 and 12.1). No market risk, directly answers "drawdown responses and kill switch" and the ratio-metric fragility on six days. Not one of the eight, but it is worth more than any of them.
3. A no-order shadow logger for F (25 Nov SPY 09:45 to 15:45), H (would-skip and outcome), and the SPY-chain GEX sign next to the SPX vendor sign (to test whether the proxy is informative at all). Cost is a few calls a day; it produces the invalidation evidence the rubric asks for. Nothing else in the eight is worth live orders.

## 12. The one cheapest read-only live check

sim_trade_max_buy_sell on US.SPY (a limit price equal to the last), reading max_sell_short_qty and max_buy_back_qty; repeat once on a SPY option code. No order. If max_sell_short_qty is zero or the call errors: A is long-only (about half its signals, expected value about zero), Leg 1 is long-only, and A moves from BUILD to SHADOW. If it is positive for the stock: A stays BUILD with both sides, and the options-short question (D) stays closed because I dropped it on other grounds. A positive answer on the option code does not change any verdict above.
