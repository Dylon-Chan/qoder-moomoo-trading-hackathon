# 05 Options-market data as a signal for the underlying (slice report)

**Verdict: ISSUES.** The slice is covered and every candidate has a rule set, but (a) I may not call Moomoo tools, so every field name, unit and population is read from the published schema and is unverified live; (b) several academic papers were paywalled, so only abstracts or search summaries were read; (c) nothing here can be backtested, because no options history exists and only six sessions remain.

Label key: **[S]** opened and read by me (URL given). **[SS]** search-result summary only, page not opened or abstract not shown. **[I]** my inference. **[G]** guess. **[OWN]** my own computation. **[NF]** looked, not found.

---

## 0. Findings that change the brief (read first)

**0.1 `quote_option_chain` is static only; the Greeks, IV and OI are on other tools.** [S] https://open.moomoo.com/api/biz/mcp/tools (I downloaded the JSON, 104 entries, and read the schemas.)
- `quote_option_chain` returns, per contract: `code, optionType, strikePrice, strikeTime, expirationCycle, lotSize, stockOwner, optionStandardType`. It has no price, IV, OI or Greeks. Max 20 expiries per call.
- Greeks, OI, IV and volume come from two places:
  - `quote_option_screen` with `field_filter` set. It returns per contract: `open_interest, oi_day_chg, oi_week_chg, volume, vol_oi_ratio, bid_price, ask_price, mid_price, implied_volatility, history_volatility, iv_hv_ratio, delta, gamma, vega, theta, strike_price (needs hp_strike_price=1), left_day, option_type, multiplier`. Page size up to 1000, paginated with `next_key`. Default sort is volume descending. If `field_filter` is omitted it returns only volume, price, change ratio and IV.
  - The market snapshot tool (up to 400 codes per call), which includes `option_open_interest, option_implied_volatility, delta, gamma, vega, theta, option_net_open_interest, option_expiry_date_distance`.
- Gamma units (per share? scaled?) are undocumented. [NF] The filter side uses Gamma x 1e5. **Verify on one live call**, and keep the Black-Scholes fallback in the code below.

**0.2 The "no historical options data" premise is partly wrong for IV.** [S] same URL.
- `quote_option_screen` can return, per underlying, `underlying_info.iv, hv (30-day), iv_rank, iv_percentile, iv_chg, iv_chg_ratio, iv_hv_ratio, iv_hv_spread, market_cap, price, change_ratio, volume, open_interest`, and `earnings.iv_crush_avg_one..four`.
- It also returns per-expiry chain statistics: `chain.expect_move` (percent), `chain.ivx`, `chain.call_volume`, `chain.put_volume`, `chain.volume`. A per-contract flag `is_first_expiry_after_earnings` exists.
- `quote_option_volatility` returns a daily-ish IV and HV time series for one contract, with `volatilityPremium` = IV minus HV, over 1 week to 1 year.
- `quote_option_exercise_probability` returns a history of the ITM probability.
- Not documented: the window used for IV rank and percentile (probably 52 weeks, **[G]**), and the exact definition of `expect_move`.

**0.3 SPX has no backend data.** [S] The `quote_option_chain` description says "US..SPX, US..NDX (no backend data)". XSP is listed as an index option type, but it is a 1/10-size contract with thin OI [I]. So any S&P gamma estimate here is **SPY-only**. SPX and SPXW, where most S&P 0DTE trading sits, are invisible. I found no clean source for the SPY share of total S&P option gamma [NF]. The academic NGE numbers below were built from SPX index options.

**0.4 Open interest is a once-a-day number.** [I] OI is published after the prior close. A GEX computed at 09:45 and at 15:15 differs only through spot and time decay. New 0DTE positions opened today are not in OI, so same-day gamma is understated.

**0.5 The "unusual activity" skill is a CLI, not an MCP tool.** [S] https://github.com/MoomooOpen/moomoo-agent-hub/blob/main/skills/unusual-skills/moomoo-unusual-derivatives-activity/SKILL.md (fetched the raw file). It calls `moomoo unusual derivatives-activity <SYMBOL> --time-range <days, default 7> --format json`. The classes are: unusual option trades (large orders), option volatility anomalies (IV percentile, IV minus HV premium), volume-price anomalies, sentiment anomalies (PCR percentile) and a comprehensive signal. The skill's own example for a large trade lists: time, call or put, volume, OI, V/OI, premium in dollars, strike, expiry. **No buyer/seller aggressor side is documented** [NF], and thresholds are server-side and unstated. The skill tells the agent to render prose and "not interpret the result as investment advice". None of the 104 MCP tool entries I listed is an equivalent. This is hard to feed to a deterministic script unless the live JSON has stable fields (check once).

---

## 1. Academic evidence table (horizon day to week)

| Signal | Definition | Horizon and size | Data the account lacks? | Tradable by a flat-by-15:50 system? |
|---|---|---|---|---|
| Option-to-stock volume O/S (Johnson & So 2012, JFE) | option volume / stock volume; unsigned | Lowest-decile O/S beats highest by 0.34% per week (19.3% a year); stronger when short-sale costs are high or option leverage is low. [S] https://ideas.repec.org/a/eee/jfinec/v106y2012i2p262-286.html | No signed volume needed, but needs a daily series for normalisation (history absent) | No. Weekly decile long-short. Weak direction veto at best. |
| Open-buy put-call ratio (Pan & Poteshman 2006, RFS) | PCR from buyer-initiated, position-opening volume (CBOE proprietary data) | Low-PCR beats high-PCR by more than 40 bp next day and more than 1% next week, risk-adjusted. Gone within weeks. [S] https://econpapers.repec.org/RePEc:oup:rfinst:v:19:y:2006:i:3:p:871-908 (abstract). Sample 1990 to 2001 [SS] | **Yes.** Needs signed open-buy classification. Moomoo gives total call and put volume only. | No. Cannot be built. |
| Which volume matters (Ge, Lin, Pearson 2016, JFE) | signed volume decomposition | Opening call purchases are the strongest predictor; leverage is the channel [SS] https://econpapers.repec.org/RePEc:eee:jfinec:v:120:y:2016:i:3:p:601-622 | Yes (signed) | No |
| IV skew / smirk (Xing, Zhang, Zhao 2010, JFQA) | OTM put IV minus ATM call IV | Steepest-smirk quintile underperforms flattest by 10.9% a year, risk-adjusted, lasting at least 6 months; steep-smirk firms have worse next-quarter earnings shocks. [S] https://econpapers.repec.org/RePEc:cup:jfinqa:v:45:y:2010:i:03:p:641-662_00 | Computable from a current chain (delta and IV per contract), history not needed for a sign | No (cross-sectional, monthly). Possible weak veto. |
| Call-minus-put IV spread (Cremers & Weinbaum 2010, JFQA) | IV(call) minus IV(put) for matched strike and expiry | Expensive-call stocks beat expensive-put stocks by 50 bp a week; stronger when option liquidity is high and stock liquidity low; **predictability declines over the sample**. [S] https://econpapers.repec.org/RePEc:cup:jfinqa:v:45:y:2010:i:02:p:335-367_00 | Computable from a current chain | Weak. Large liquid names are the weak case by the paper's own conditions. |
| Change in IV (An, Ang, Bali, Cakici 2014, JF) | lagged monthly change in call IV (put IV change has the opposite sign) | About 1% a month, quintile 5 minus 1, up to 6 months. [SS] https://papers.ssrn.com/abstract=2008902 | Needs IV history of the contract (the `quote_option_volatility` series may supply it) | No. Monthly horizon. |
| Option order imbalance (Hu 2014, JFE) | option-induced stock order imbalance (delta-weighted, signed) | Predicts cross-section of returns [SS] https://econpapers.repec.org/RePEc:eee:jfinec:v:111:y:2014:i:3:p:625-645 (no abstract text shown) | Yes (signed) | No |
| Option volume before events | call volume imbalance before takeovers (Cao, Chen, Griffin 2005); abnormal volume before about 25% of takeovers (Augustin, Brenner, Subrahmanyam 2019) | Informative only before extreme events; in normal periods option volume carries no information. [SS] https://www.econbiz.de/Record/informational-content-of-option-volume-prior-to-takeovers/10005368968 ; https://econpapers.repec.org/RePEc:inm:ormnsc:v:65:y:2019:i:12:p:5697-5720 | Needs event labels; M&A is not a schedulable trade | No |
| Following CNBC "unusual option activity" (Jiang & Strong, working paper, 2014 to 2018) | stocks featured on a TV segment | No abnormal return from the covered trades; a significant reversal after coverage; truly unusual call volume (measured against the stock's total option volume) does predict positive returns over weeks. [SS] https://www.institutionalinvestor.com/article/2bsx1291ksdkihtqnf6yo/portfolio/is-it-worth-following-the-smart-money (news summary; I did not find the paper itself) | Needs recent total option volume per stock (the screener gives `vol_avg` 5/10/20/30 day) | Negative evidence for retail-visible flow |
| Price-pressure alternative (Goncalves-Pinto et al. 2020, Mgmt Sci) | option-implied vs stock value gap | Argues the predictability is mainly stock price pressure, not informed option trading [SS] https://econpapers.repec.org/RePEc:inm:ormnsc:v:66:y:2020:i:9:p:3903-3926 | n/a | Cuts against these signals as "information" |
| Retail option losses (Bryzgalova, Pavlova, Sikorskaya, JF 2023) | retail option trades | Retail lost $1.14bn Nov 2019 to Jun 2021 assuming a 10-day hold, mainly through spreads. [SS] https://london.edu/faculty-and-research/academic-research/r/retail-trading-in-options-and-the-rise-of-the-big-three-wholesalers | n/a | Cost warning |

**Bottom line on the cross-sectional papers** [I]: they are decile long-short results at weekly to monthly horizons, built on whole-market panels and in several cases on signed data the account lacks. None of them is evidence about a single stock or SPY over a few hours. They do not fit a system flat by 15:50. Their only realistic use here is a weak direction veto on the opening-range leg (candidate 4). With six sessions left, none can be validated.

---

## 2. Dealer gamma (GEX)

**What the papers say.**
- Baltussen, Da, Lammers, Martens (2021, JFE) [S] https://academicweb.nd.edu/~zda/intramom.pdf (downloaded and read):
  - Last-30-minute return is positively predicted by the return over the rest of the day, in 60+ futures, 1974 to 2020; reverts over following days; "annualized Sharpe ratios between 0.87 and 1.73 at the asset class level" for the simple timing strategy (cost treatment not confirmed by me).
  - NGE proxy (eq. 13-15): calls `+Gamma x OI x 100 x P`, puts `-Gamma x OI x 100 x P`, summed over all strikes and maturities of **SPX index options**, divided by index market value. Assumes customers sell calls and buy puts, dealers hedge exactly to delta. Used OptionMetrics 1996 to 2017, SqueezeMetrics to May 2020.
  - Table 7 (S&P 500 futures, 1996 to May 2020; 2930 negative-NGE days, 3158 positive): regression of last-half-hour return on return-until-last-half-hour, using NGE of the **previous** day. Negative NGE: slope 6.63 (t = 4.78), R-squared 3.58%. Non-negative NGE: slope 0.82 (t = 1.03), R-squared 0.05%. The table notes coefficients are scaled by 100, so on a negative-gamma day a +1% rest-of-day move maps to about +6.6 bp in the last half hour (my reading of the scaling, [I]). **On positive-gamma days momentum is absent, not reversed.**
- Barbon & Buraschi, "Gamma Fragility" (2021 working paper) [S] http://www.abarbon.com/assets/Barbon_Buraschi_2021_Gamma_Fragility.pdf (downloaded and read): negative ex-ante gamma imbalance plus illiquidity gives intraday momentum, positive gives reversal; the effect is **stronger for the least liquid underlyings** and peaks at a 60-minute return horizon. The proxy uses signed dealer inventory (broker-dealer minus customer, following Ni, Pearson, Poteshman, White) from OCC-type data. **Not replicable from raw OI.** SPY is the most liquid underlying, so the paper predicts the weakest effect there. No numeric effect sizes in the abstract; I did not extract them from the body.
- SqueezeMetrics GEX white paper [S] https://squeezemetrics.com/download/white_paper.pdf (downloaded and read): GEX = Gamma x OI x 100 for calls, x (-100) for puts. High GEX predicts low volatility: 1-day SPX standard deviation of 0.55% in the highest GEX quartile vs 0.85% in the second-highest (the paper's own comparison; no sample dates in the text I read, and it is a vendor paper). It forecasts **volatility, not direction**. Shows an "exponential increase" in volatility as GEX goes below zero.
- Counter-evidence on the sign assumption and on size:
  - Cboe (Sept 2023) [S] https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options: SPX 0DTE customer flow is "remarkably balanced"; on 15 Aug 2023 market makers ended about 3k contracts net short (about 3% of gross volume); median market-maker net gamma at 15:30 about +$173m, interquartile range -$1.1bn to +$2.4bn; no rise in gap moves. Exchange with an interest in the conclusion. This directly undermines "customers are net long puts, short calls" for 0DTE.
  - Adams et al., "Do S&P500 Options Increase Market Volatility? Evidence from 0DTEs" (SSRN 5641974) [S via Quantpedia summary, paper page itself returned 403] https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/: market-maker net gamma predicts **lower** volatility over the next 10 minutes (fading after about an hour), and higher net gamma predicts reversals in E-mini order flow and negative momentum in high-frequency returns. Uses a signed-inventory measure following Ni et al. [I]; the summary does not say.
  - Pinning: Ni, Pearson, Poteshman 2005 (stocks close near strikes on expiry dates) [SS] https://econpapers.repec.org/RePEc:eee:jfinec:v:78:y:2005:i:1:p:49-87 (page had no abstract); Golez & Jackwerth 2012 (S&P 500 futures pulled toward ATM strike on serial-option expiry days, 1992 to 2009; at least $115m per day) [SS] https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:3:p:566-585. A 2026 Substack found no pinning 2016 to 2025 [SS, low quality]. Old, mostly pre-0DTE evidence.

**Can a usable GEX come from one polled SPY chain with stdlib Python?** Mechanically yes; economically only the sign, and only weakly.
- Inputs: one `quote_option_screen` run (market category 0 = US_STOCK, underlying filter `101` = SPY, `left_day` 0..30, `field_filter`: `option_type, hp_strike_price, left_day, open_interest, gamma, implied_volatility, underlying_info.price`, paginate with `limit=1000`) or snapshot calls in blocks of 400 codes. The number of pages and the latency per call are unknown [NF].
- Script (tested on a synthetic chain only; NOT on real Moomoo output): `/private/tmp/claude-502/-Users-cdg0001108-Documents-ws/d7645e1e-8d11-4460-881f-ec84c2026386/scratchpad/code05/gex.py`. It computes `NGE$ = S*S*0.01 * sum(sign * gamma * OI * 100)`, with a Black-Scholes gamma fallback from `implied_volatility` if vendor gamma is missing, a gamma-flip level by re-evaluating at shifted spots, and the max-OI strike for 0DTE.
- Limits: SPY-only (0.3), OI stale intraday (0.4), assumed dealer sign, no history to set a magnitude threshold. Use the **sign** only. [I]

---

## 3. Implied move vs realised move

- Chain-level `chain.expect_move` (percent, per expiry) is documented [S, 0.2]; its definition is not. Cross-check against the ATM straddle: `(call_mid + put_mid) / spot` at the strike nearest spot, from `mid_price` or bid and ask in the screener. A one-day straddle is about 0.8 x the one-day standard deviation (inferred from normality, [I]).
- **[OWN] realised vs implied on the index, last year.** Data: FRED S&P 500 close and VIX close (https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500 and ?id=VIXCLS, downloaded; SP500 returned only 250 days, 18 Nov 2025 to 16 Nov 2026). Implied one-day standard deviation = prior VIX / sqrt(252). Result: mean absolute close-to-close move 0.648% vs a VIX-implied straddle of 0.911%, ratio 0.71; realised daily standard deviation 0.867% vs 1.161% implied. Share of days with |move| above 1.0 x implied standard deviation was 16.0% (normal would give 31.7%); above 0.8 x, 23.6%. Caveats: one year, 30-day VIX not a 1-day implied, close-to-close not an intraday range. So an "expected move fully spent" gate set at 100% of implied would almost never bind, and any threshold is a guess [G].
- Context: VIX closed 22.91 on 16 Nov and 25.46 on 17 Nov 2026 (FRED VIXCLS, above). Implied is richer than realised on average, which is the variance risk premium. [S for the data, I for interpretation]
- Direct literature on using the straddle as an intraday target or "range spent" filter for breakout entries: [NF].

---

## 4. IV rank / percentile without history

- Best proxy is the one Moomoo already computes: `underlying_info.iv_rank` and `iv_percentile` from the screener [S, 0.2]. Window undocumented.
- Fallbacks: (a) `iv_hv_ratio` and `iv_hv_spread` (30-day HV vs IV), also in the screener; (b) `quote_option_volatility` on the ATM contract with `query_time_period=5` (1 year) to compute your own rank; contract-specific, so tenor drift biases it [I]; (c) term-structure slope = ATM IV of the nearest expiry at least 2 days out divided by ATM IV of the 30-day expiry, from a few screener rows; above 1 (inversion) signals stress [I, the usual market reading, no source opened]; (d) IV vs HV computed from daily bars via `get_history_kline` as a cross-check of (a).
- Evidence that IV rank predicts opening-range-breakout or last-half-hour profitability: [NF]. The only related hint is the Zarattini, Aziz, Barbon SPY intraday-momentum paper (SFI 24-97), reported via search summary to do better in high-volatility regimes (Sharpe 3.50 when VIX above 40) [SS] https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy. That argues against throttling momentum legs just because volatility is high.

---

## 5. Ranked candidates (max 5)

Ranking test: is the evidence about the variable the existing leg trades, and is the signal computable from documented fields? Only candidate 1 passes both; the rest pass one or neither.

Round-trip cost used throughout (stock fee schedule in CONTEXT): $0.99 per order x 2, plus $0.000166 per share sold. SPY is about 741 (SP500 7416.59 on 16 Nov / 10, [I]). A $15k position (the 15% cap) is about 20 shares: about $1.98 plus $0.003, or about 1.3 bp of notional. At the $40k per-ticker cap (54 shares) about 0.5 bp. Spread on SPY is about 1 cent (0.14 bp) [I]. None of these candidates trades options, so the $0.97 per contract per side does not apply.

### Candidate 1. GEX-sign gate on Leg 2 (SPY last half hour)
- **Thesis.** Last-half-hour momentum is concentrated on days when dealers are net short gamma and is statistically absent on net-long-gamma days, so size the existing leg by the sign of SPY net gamma.
- **Rules (script).**
  1. At the first cycle at or after 09:45 ET (and again at 15:15 as a logged sanity check only), fetch the SPY screener rows for expiries 0 to 30 days.
  2. `NGE = sum(+gamma*OI*100 for calls, -gamma*OI*100 for puts) * spot^2 * 0.01` (gex.py).
  3. If `NGE < 0`: Leg 2 size multiplier 1.0. If `NGE >= 0`: multiplier 0.5 [G] (hard skip is the paper-faithful option, but the sign here is a noisy SPY-only proxy, so keep a floor). If the screener returns fewer than 200 usable rows, vendor gamma is missing for more than 20% of OI, or the 09:45 and 15:15 signs differ: multiplier 0.5.
  4. Log NGE, flip level and max-0DTE-OI strike for the documentation score.
- **Evidence.** Baltussen et al. Table 7 above [S]: slope 6.63 (t 4.78, R-squared 3.58%) on negative-NGE days vs 0.82 (t 1.03, R-squared 0.05%) otherwise, S&P 500 futures 1996 to May 2020, SPX options. Strategy Sharpe 0.87 to 1.73 at asset-class level for the unconditional timing rule (paper's Table 6; I did not confirm cost treatment).
- **Cost and edge arithmetic.** [I] 6.6 bp expected last-half-hour move on a +1% day, but on a typical +0.3% rest-of-day move it is about 2 bp, against 1.3 bp fee drag at $15k (0.5 bp at $40k). So the gate matters most for skipping small-signal days; also consider requiring `|rest_of_day| >= 0.4%` [G].
- **Feasibility.** High. One screener pass, stdlib arithmetic, about 1 to 2 hours to build and test against live output. **Fits the constraints.** On 27 Nov the half-day closes 13:00 ET (options 13:15), so the last half hour is 12:30 to 13:00 [S] https://www.nyse.com/trade/hours-calendars. 26 Nov is closed [S same].
- **Main failure mode.** Wrong sign: SPY-only OI, balanced 0DTE flow (Cboe) and stale OI can flip the sign on any day. Also, there is no way to validate the gate on the 4 to 5 remaining Leg 2 trades.
- **Invalidates it.** In forward logging, last-half-hour returns after positive-NGE days look the same as after negative-NGE days across all sessions, or NGE flips sign between the 09:45 and 15:15 reads on most days, or vendor gamma is missing or off-scale.
- **Calendar caveat.** 20 Nov 2026 is the monthly equity and index options expiry [S] https://www.macroption.com/options-expiration-calendar/ (I could not reach OCC or Cboe pages). OI on 20 Nov morning includes the full monthly expiry; NGE on 23 Nov will look very different once it rolls off. [I]

### Candidate 2. Expected-move "range already spent" gate and target cap (Leg 1 stocks, Leg 2 SPY)
- **Thesis.** Entering a breakout after the stock has already covered most of what the option market says it will move in a day leaves less room, and the implied move overstates realised on average.
- **Rules.**
  1. For each candidate ticker, from the screener read `chain.expect_move` for the nearest expiry at least 1 day out. Cross-check against the ATM straddle: `(call_mid + put_mid)/spot` at the nearest strike; use the straddle if the two disagree by more than 30% [G].
  2. If `is_first_expiry_after_earnings` is true for that expiry, the move includes the earnings jump; use the next expiry for intraday scaling, or skip the gate for names reporting that day [I].
  3. Reject the breakout entry if `abs(last - day_open) / (EM * open) >= 0.60` [G] (own data above: realised about 0.71 of straddle on average, so 0.6 is "most of an average day").
  4. Cap the profit target at `0.5 * EM * entry` [G]; keep the existing 0.5 ATR stop.
  5. Skip when the straddle bid-ask spread is more than 10% of mid (stale chain) [G].
- **Evidence.** The mechanism is [I]. What I opened: the one-year index comparison [OWN] and the field definitions [S]. Direct evidence for this filter on breakouts: [NF].
- **Cost.** No extra trades; it removes trades, so it saves $1.98 per round trip skipped at $15k.
- **Feasibility.** High, one screener field per name. Cost is extra API calls for each stock in play (one call per underlying, or batched in one screener query).
- **Failure mode.** Single-stock chains are wide and stale outside the first hour; `expect_move` definition is undocumented, so units may be wrong (percent vs fraction, one-sided vs two-sided).
- **Invalidates it.** Skipped breakouts outperform taken ones in the log; or `expect_move` diverges from the straddle by more than 30% most of the time.

### Candidate 3. Volatility-state risk scaler (IV rank, IV minus HV, term-structure slope)
- **Thesis.** Position risk should shrink when the option market says the stock is in an unusually high or inverted volatility state, because the 0.5 ATR stop is checked only every 15 minutes and fast moves overshoot.
- **Rules.**
  1. Read `underlying_info.iv_rank`, `iv_percentile`, `iv_hv_ratio` from the screener per name, and the SPY term-structure slope (c in section 4).
  2. If `iv_percentile >= 90` or `iv_hv_ratio >= 1.5` [G]: per-trade risk 0.25% becomes 0.15% (multiplier 0.6).
  3. If the SPY term-structure slope is above 1.0 (inverted): Leg 2 and Leg 1 total gross capped at 60% [G].
  4. Do not use it to switch off Leg 2 in high-volatility regimes, because the best available evidence points the other way (section 4).
- **Evidence.** Risk-design rationale only. Data availability is [S]; any return evidence for the scaler is [NF].
- **Cost.** None directly.
- **Feasibility.** High (same screener call as candidate 2).
- **Failure mode.** Moomoo's IV rank window is undocumented; thresholds are guesses; it can cut size right before the best days.
- **Invalidates it.** If scaled-down days have materially better risk-adjusted outcomes than scaled-up days, reverse the sign.
- **Value.** Mainly for the "strategy and risk design" judging criterion (30%), not for return.

### Candidate 4. Option-implied direction veto on Leg 1 (ORB long or short)
- **Thesis.** When call and put implied volatilities, or put skew, lean against the breakout direction, the option market is weakly disagreeing, so skip.
- **Rules.**
  1. For the nearest expiry at least 5 days out, at the strike nearest spot, read `implied_volatility` for the call and the put.
  2. `cp_spread = IV_call - IV_put`. Also `skew = IV(put, delta about -0.25) - IV(call, ATM)`.
  3. Long breakout: skip if `cp_spread < -3` vol points or if skew is above 8 vol points [G for both thresholds]. Short breakout: mirror.
  4. Require tight quotes (spread below 10% of mid) for both legs; otherwise do not veto.
- **Evidence.** Cremers & Weinbaum (50 bp a week; weaker in large liquid names; declining over time) [S]; Xing, Zhang, Zhao (10.9% a year; 6+ months) [S]; Goncalves-Pinto et al. (price pressure, not information) [SS]. All weekly-to-monthly cross-sectional. None tests an intraday filter.
- **Cost.** None directly.
- **Feasibility.** Medium (needs per-name chain reads; thin liquidity on mid-cap chains).
- **Failure mode.** The signal does not apply to the horizon; the filter simply removes about 10 to 30% of trades at random relative to the edge.
- **Invalidates it.** Vetoed trades perform no worse than taken trades.
- **Rank reason.** Weak evidence, but cheap.

### Candidate 5. Opex and 0DTE pin / positive-gamma fade on SPY (log only, do not trade)
- **Thesis.** With large net positive gamma and spot within a few bp of the max-OI strike, dealer hedging stabilises price into the close.
- **Rules (shadow mode).** At 15:15, if `NGE > 0` and `abs(spot - max_OI_strike_0DTE)/spot < 0.1%` [G], record a "pin day" flag and the close-to-close deviation from that strike. No order.
- **Evidence.** Mixed to weak: Ni et al. 2005 and Golez-Jackwerth 2012 (pre-0DTE) [SS]; Adams et al. (net gamma predicts reversals over 10 to 60 minutes) [S via summary]; Cboe says market-maker hedging is de minimis (about 0.2% of S&P daily liquidity in a 2025 update, per search summary only [SS]); the Barbon & Buraschi reversal result needs signed data and is weakest in liquid underlyings. Expected edge is a few bp against 1.3 bp of fees: not worth building a leg for, and 20 Nov (monthly opex) is a one-off.
- **Value.** A documented invalidation test for candidate 1: if "pin days" show no reversal, that supports dropping the positive-gamma fade idea.
- **Failure mode, invalidation.** As candidate 1.

### Considered and rejected
- **Following Moomoo "unusual option trades".** Evidence for: unusual call volume before takeovers (Cao et al., Augustin et al.) and truly unusual call volume in weeks after (Jiang & Strong) [SS]. Evidence against: TV-covered flow reverses (Jiang & Strong) [SS]; retail option trading loses to spreads (Bryzgalova et al.) [SS]; Pan-Poteshman edge needs open-buy signed volume that Moomoo's output does not document (0.5) [NF]; thresholds are server-side; the tool is a CLI returning prose, not a deterministic feed. Rejected.
- **Pan-Poteshman put-call ratio, option order imbalance (Hu), IV-change factor.** Need signed volume or monthly IV history; wrong horizon.
- **Standalone intraday mean-reversion leg on positive-gamma days.** Baltussen finds no significant momentum on those days, not reversal; reversal evidence depends on signed data and illiquid names.
- **Straddle selling or long-vol trades on implied-vs-realised gaps.** Outside this slice (premium strategies); the index one-year ratio of 0.71 [OWN] is only a pointer.

---

## 6. What I could not do or verify
- No live Moomoo call, so field names, scaling (gamma, `expect_move`, IV percent vs fraction) and rate limits are unverified.
- Opened in full: Baltussen et al. PDF, Gamma Fragility PDF, SqueezeMetrics PDF, Moomoo tools JSON, the unusual-activity SKILL.md, Cboe 0DTE post, Quantpedia summary of Adams et al., abstracts of Pan-Poteshman, Johnson-So, Cremers-Weinbaum, Xing-Zhang-Zhao, NYSE hours page, Macroption calendar, FRED data.
- Search summary or snippet only (not opened, or abstract not shown): Ge-Lin-Pearson, Hu, Cao-Chen-Griffin, Augustin et al., An-Ang-Bali-Cakici, Jiang-Strong (news coverage only), Goncalves-Pinto et al., Ni-Pearson-Poteshman (page had no abstract), Golez-Jackwerth, Bryzgalova et al., Zarattini-Aziz-Barbon (SFI 24-97). The SSRN page for Dim-Eraker-Vilkov returned 403, so that paper is not used.
- SPY weekday expiries (Mon to Fri) are assumed [I]; confirm with `quote_option_expiration_date`.
- No firm calendar claim beyond: 20 Nov 2026 monthly expiry (Macroption), 26 Nov closed and 27 Nov 13:00 close with options 13:15 (NYSE page). Earnings and macro dates were not in my slice.
- Nothing here is investment advice; it is research for a simulated competition account.
