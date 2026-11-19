# 07 Scoring and portfolio construction: how to win the score

Status: **ISSUES**. Slice covered with sourced material, but the key fact (the exact risk-adjusted formula) is not published, so the metric table below is conditional. Everything is for a simulated account, not investment advice.

Labels: [S] sourced (page opened by me, URL given), [S-snip] sourced from a search-result snippet, page not opened, [I] inferred, [G] guess. Numbers marked "calc" come from `/private/tmp/claude-502/-Users-cdg0001108-Documents-ws/d7645e1e-8d11-4460-881f-ec84c2026386/scratchpad/swarm/07_calc.py` (stdlib only, rerunnable, seeded).

---

## 0. Bottom line

1. The formula for "risk-adjusted return" is **not published**. I found nothing naming Sharpe, drawdown, volatility or a leaderboard score. Do not optimise for one metric. Build a book that scores acceptably under all of them.
2. On 6 to 8 daily observations every ratio metric is mostly noise. The standard error of an annualised Sharpe is about 5.6 (8 days). A zero-edge book gets an annualised Sharpe above 5 about one time in five (calc). A judge who understands this will weight the documented process more than the number.
3. This is not a top-rank-by-P&L tournament. Return-linked scoring is at most 25% (plus whatever the panel reads into returns in the 30% rubric). A blow-up costs the 25% and also damages the 30% "strategy and risk design" score ("a high-risk approach may score lower on strategy and risk management, even if it is profitable", FAQ). Payoff is concave in variance. **Keep variance low, add a small convex sleeve, never sell naked premium.**
4. Recommended shape: existing equity legs under a halved-when-ahead risk budget, a small long-option sleeve (one 1DTE SPY contract a day, $250 to $350 premium, none when ahead), zero short premium in every state, the rest unused risk budget. Sections 9 and 12.
5. A SPY put or collar on an intraday-flat book is nearly pointless. If you want a hedge, hedge net beta with SPY shares. Section 6.

---

## 1. What "risk-adjusted return" probably means here

### 1.1 What is published (all [S] unless marked)

Source: event page https://luma.com/oezyv35j and handbook https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/ (the handbook fetch is truncated at 100,000 of 138,639 characters on the first read; I read the remainder with offset 100000, which holds Judging, FAQ and Terms).

- Weights: risk-adjusted return 25%, Qoder usage 30%, strategy and risk design 30%, reusability and documentation 15%. The page says these are "subjected to change".
- Wording: "Trading performance evaluated relative to the risks taken." No formula, no mention of Sharpe, maximum drawdown, volatility or a leaderboard on the Luma page.
- Terms clause 2: a participant "will not be selected as a winner based solely on absolute investment returns".
- FAQ: "Strong returns do not guarantee a strong overall score. A high-risk approach may score lower on strategy and risk management, even if it is profitable." and "Judges also consider returns, trade execution, and your overall agent-based trading framework."
- Shortlist: Luma says "The top 10 entries will be shortlisted for final judging." Terms clause 2 says "the five (5) participants with the highest final scores" receive prizes; the prize table lists ranks 1 to 3 plus an Honorable Mention. These disagree; treat the final score as a composite, and the top 10 as a composite cut.
- Dates: trading 17 to 28 Nov (Luma), submission 30 Nov 23:59 SGT, finalist presentation 8 Dec. So the deck, the decision logs and the fills are scored **after** trading ends; there is time to curate evidence.
- Results use regular-market closing prices on the final day; after-hours trades on the final day are excluded (Terms, paper-trading T&C section 9).
- Integrity: profits "through cheating, manipulation, unauthorised activity, or exploitation of system vulnerabilities will be disqualified" (T&C section 11). Selling tail risk is not cheating, but a judge reading "manipulation" next to a zero-volatility record is a risk. [I]
- "Judges replay your runs" (handbook 8.2). Deterministic rules and pinned versions matter.
- Not found: tie-break rule, minimum trade count, any definition of drawdown beyond "drawdown responses" under strategy and risk design.

### 1.2 Other Moomoo and Futu contests

- Moomoo MY help page for the US Stock Paper Trading Competition (Sept to Oct 2023), https://moomoo.com/my/support/topic9_31 [S]: "Participants will be ranked according to their total profit and loss % (P/L %)", measured from US$100,000 starting NAV to ending NAV. No Sharpe, drawdown or volatility. No tie-break stated on that page. Weekly Top 5 by weekly P/L%.
- Search snippets for other regional pages (au, sg, my help centres) and a Benzinga rules page also say P/L% ranking and mention tie-break by registration time [S-snip]. The Benzinga page returned HTTP 403 so I did not open it.
- Result: **no Moomoo or Futu contest page I found publishes Sharpe, max drawdown, return-over-drawdown or volatility on a leaderboard.** Their native leaderboards rank by P/L%. "Not published" for anything else.

### 1.3 Most likely reading [I]

A hybrid. The challenge is run by Qoder and Moomoo for an AI-agent showcase, scores four rubric lines, and the platform only shows P/L% natively. The risk-adjusted 25% is therefore most likely computed or eyeballed by organisers from the NAV or fills data you submit: some of {total return, daily volatility or Sharpe-like ratio, maximum drawdown, return over drawdown}, or a panel's judgement of return relative to the stated risk limits. A likely failure case for a zero-variance record is a divide-by-zero handled as NaN, a cap, or an exclusion; the behaviour is unknown.

Practical consequence: **submit your own risk report** (daily NAV series, daily returns, max drawdown, Sharpe with its standard error, Sortino, return over max drawdown, worst day, kill-switch log). You choose the framing, and it shows the team understands the sample-size problem.

---

## 2. Statistics of the metrics on 6 to 8 daily observations

Sources: Lo 2002 "The Statistics of Sharpe Ratios", Financial Analysts Journal 58(4) 36-52 (publication details [S-snip]; the Berkeley-hosted PDF refused the connection and the CFA page was not opened). The IID asymptotic variance formula, Var(SR_hat) = (1 + SR^2/2)/n, I read as reproduced in Benhamou, https://arxiv.org/pdf/1808.04233v3 [S] (proposition 1, the expression with 1+SR^2/2 and n; the paper says it tightens Lo's bound). Benhamou also tabulates a small-sample upward bias of the empirical Sharpe: bias factor 1.77 at n=3 and 1.19 at n=6, 1.075 at n=12 (monthly data example, Table 1) [S].

All figures below are my calc.

### 2.1 Standard error of Sharpe

SE(daily SR) = sqrt((1 + SR_d^2/2)/n). Annualise by sqrt(252) (the naive IID shortcut; Lo shows it breaks under autocorrelation, and a 6 to 8 day intraday-flat book has no usable autocorrelation estimate).

| n days | SE of annualised SR (true SR 0 to 5) |
|---|---|
| 6 | 6.5 |
| 8 | 5.6 |
| 12 | 4.6 |
| 25 | 3.2 |
| 60 | 2.0 |
| 250 | 1.0 |

The SE barely depends on the true Sharpe at these sizes. A measured annualised Sharpe of 10 over 8 days has a 95% interval of about -1 to +21.

Zero-skill null (normal daily returns, 40,000 draws): P(annualised Sharpe > 5) = 24% at n=6 and 20% at n=8; P(> 10) = 9% and 6%; 95th percentile 13.0 and 10.7. **A coin-flipper outscores a real edge about a fifth of the time.** Do not tune to a measured Sharpe.

Bailey and Lopez de Prado's minimum track record length (secondary sources only [S-snip]: SLCG practice note and PerformanceAnalytics docs) scales as [1 + SR^2/2 - SR*skew + SR^2*(kurt-3)/4] (z/(SR - SR*))^2. Negative skew and fat tails lengthen the required record. Eight days is nowhere near it for any plausible SR.

### 2.2 How one bad day dominates (calc)

Base: seven days of +0.15% to +0.35% (total ~+1.7%), then day 8:

| day 8 | total | ann. Sharpe | Sortino (daily) | max DD | return/DD |
|---|---|---|---|---|---|
| +0.25% | +1.97% | 62 | inf | 0% | inf |
| 0% | +1.71% | 32 | inf | 0% | inf |
| -0.25% | +1.46% | 15.6 | 2.05 | 0.25% | 5.8 |
| -0.5% | +1.20% | 8.8 | 0.85 | 0.50% | 2.4 |
| -1.0% | +0.70% | 3.1 | 0.25 | 1.0% | 0.70 |
| -2.0% | -0.32% | -0.7 | -0.05 | 2.0% | -0.16 |
| -3.0% | -1.34% | -2.2 | -0.15 | 3.0% | -0.45 |

One -1% day against a ~+0.25% base cuts the Sharpe from about 62 to 3 (a 95% cut) and the return/DD from infinity to 0.7. Eight observations, so a single day carries 12.5% of the weight in the mean and a much larger share of the variance. The same -1% day in a 250-day year would barely move anything.

### 2.3 Zero-volatility and all-positive records (calc)

- Constant positive daily return: SD = 0, Sharpe = +infinity (or an error). Sortino with no negative day: downside deviation 0, infinity or NaN. Max drawdown 0, so return/DD and Calmar undefined or infinite.
- All-zero (cash): 0/0, NaN. A cash book scores undefined on Sharpe and Sortino, and "0 return over 0 drawdown".
- Any single down day turns infinity into a finite number, so the implementer's guard (cap, exclude, add epsilon) decides the leaderboard. Unknown. Do not depend on it either way.
- "One big win, rest flat" (0,0,0,0,0,0,0,+4%): Sharpe 5.6 annualised, Sortino infinite (no downside), DD 0. Flat days do not hurt Sortino or drawdown.
- A sparse-trading book (trade only on A+ setups, cash otherwise) gets flat days that count as zero, not as negatives. Under Sharpe, if a fraction f of days are active, the mean scales with f and the SD with about sqrt(f), so the daily Sharpe falls by about sqrt(f): half the days active costs about 30% of the Sharpe. Sortino and drawdown are not hurt by flat days.

### 2.4 Which payoff shape wins under each metric (illustrative cases, calc, 8 days)

| Case | total | ann. Sharpe | Sortino | maxDD | ret/DD |
|---|---|---|---|---|---|
| A steady small wins | +2.1% | 29.6 | inf | 0 | inf |
| A with one -1% day | +1.0% | 4.2 | 0.35 | 1.0% | 1.0 |
| B2 short premium, no tail | +2.0% | 60.6 | inf | 0 | inf |
| B3 short premium, tail on day 8 (-3%) | -1.3% | -2.2 | -0.15 | 3.0% | -0.43 |
| C long option, two hits (+1.5, +0.8, six bleeds -0.3) | +0.5% | 1.4 | 0.24 | 0.9% | 0.54 |
| C2 long option, no hits | -2.4% | n/a (SD 0) | -1.0 | 2.4% | -1.0 |
| C3 long option, one +3.0% hit | +0.9% | 1.5 | 0.40 | 1.5% | 0.57 |
| D2 coin-flip 5W 3L at +-0.8% | +1.6% | 3.8 | 0.41 | 0.8% | 2.0 |
| E one big win, rest flat | +4.0% | 5.6 | inf | 0 | inf |

Reading: the metric rewards a clean record and punishes any outlier day. Short premium dominates **when the tail does not hit** and is catastrophic when it does. Long options lose bleed every day and can show a drawdown even with zero risky outcomes (C2 drawdown 2.4% from pure theta).

---

## 3. Manipulation with options and what it means here

Source: Goetzmann, Ingersoll, Spiegel, Welch, "Portfolio Performance Manipulation and Manipulation-Proof Performance Measures", Review of Financial Studies 20(5) 1503-1546 (2007); I read the 2006 Yale working paper, https://repec.som.yale.edu/icfpub/publications/2471.pdf [S] (PDF text extracted locally).

What I read there:
- "We show here that portfolios using dynamic strategies investing in index puts and calls can be used to manipulate the common portfolio measures", including the Sharpe ratio and the Sortino ratio, "even when only very liquid options are used and when transactions costs are extremely large."
- Their toy example: sell one out-of-the-money option in month 1 of a 36-month evaluation, hold the risk-free asset otherwise. If it expires worthless the record has "a zero standard deviation, a positive excess return, and thus an infinite Sharpe ratio". Positive probability of that, so the expected measured Sharpe is infinite.
- The proposed manipulation-proof measure is a power-utility average: Theta = 1/((1-rho) dt) ln( (1/T) sum [ (1+r_t)/(1+r_f) ]^(1-rho) ). Worked example in the paper: returns -0.1, 0.05, 0.17, -0.02, rf 0.01, give 1.036 at rho 2 and 1.109 at rho 3.

Implications here (inferred unless noted):

1. A short-vol book (sell OTM calls or puts, collect premium, hold) gives the best measured Sharpe, Sortino and drawdown on this sample **if no tail event occurs**. Calc: a book with a 5%/day chance of a -4% day and +0.2% otherwise has expected value about -0.01%/day, yet P(clean 6 days) = 74%, P(clean 8 days) = 66%. The measured record is spectacular two times in three and the expected return is zero or negative.
2. If the tail hits (index gap, single-name earnings gap, a halt), the book loses 3% to 4% of equity in a day. That breaches the 1% daily loss stop and approaches the 4% drawdown kill switch. Calc B3: Sharpe -2.2, drawdown 3%, return/DD -0.43. In this system the stop cannot act: stops are polled every 15 minutes, there are no resting stops, ITM options auto-exercise after the close "if funds allow, otherwise forced liquidation" (handbook). A naked short has undefined risk through the 6-day window.
3. Scoring: only 25% is return-linked. 30% is the rubric that rewards "a clear trading thesis and edge, defined conditions that invalidate the strategy, and robust risk controls, including position limits, drawdown responses, and kill switches". A short-premium sleeve has no stated edge other than the variance risk premium, and the evidence that the variance risk premium exists is long-horizon, not 6 days. Bondarenko, "Why Are Put Options So Expensive?", Quarterly Journal of Finance 2014 [S-snip]: historical index put prices too high for canonical models; alphas of the order of 23% a month in an early working-paper version on 1987-2000 data [S-snip, older version]. That is a **long-run harvest with rare crashes**, not something a 6-day window can sample fairly.
4. The MPPM point: with daily returns of order +-1%, the power-utility measure is nearly the mean return (calc, appended to `07_calc.py`, rho 2 and 3: steady wins 66%, short premium clean 63%, short premium with one -3% day -44%, one big win 120%, cash 0%). It punishes only tail days. So if the organisers use something like it, the clean short-vol record scores about the same as the steady record, and one tail day wipes it. There is no scoring upside to selling premium beyond steady equity wins, only downside.
5. Possible judging read: the rubric says "defined conditions that invalidate the strategy". A short-premium sleeve whose invalidation is "a tail day" is hard to defend. A defined-risk credit spread has a stated max loss. Each leg is a separate order (briefing), so legging risk exists. [I]

Verdict: **no naked short premium. If any short premium at all, a defined-risk vertical with max loss at or below 0.1% of equity, only in the "level" case, as a documented small sleeve.** Under the "ahead" and "behind" cases, zero.

---

## 4. Tournament theory and what to do

Sources opened:
- Brown, Harlow, Starks 1996, "Of Tournaments and Temptations", Journal of Finance 51(1) 85-110; abstract via https://econpapers.repec.org/RePEc:bla:jfinan:v:51:y:1996:i:1:p:85-110 [S]: 334 growth funds, 1976 to 1991; mid-year losers raised fund volatility in the latter part of the assessment period more than mid-year winners.
- Taylor 2003, Journal of Economic Behavior and Organization 50(3) 373-383: two-period model of the BHS tournament plus tests on weekly returns of 660 funds, 1984 to 1996, abstract only [S-snip]. I could not confirm his result on how leaders behave. Not found.
- Contested direction: Chen, Hughson, Stoughton and Basak, Pavlova model that interim winners take more volatility under some constraints; Genakos and Pagliero find an inverted-U in interim rank: risk peaks just behind the leaders [S-snip, search summary; the Genakos PDF returned 403]. INSEAD summary of Boyle and Shapira on a first-place-only contest (the Jeopardy tournament of champions): leaders take bigger risks to hold the lead, and those just behind forget the second aim of avoiding ruin, https://knowledge.insead.edu/entrepreneurship/rank-and-risk-among-traders [S]. Kirchler, Lindner, Weitzel (JF 2018) on rank incentives raising risk-taking of under-performers [S-snip].

Conclusion from the literature: the direction of tournament risk-taking is empirically contested; the standard result (trailers gamble) holds for **winner-takes-most prizes tied to a single ranked outcome with concave penalties for ruin absent**. Here:

- The ranked outcome is a composite where return-linked weight is 25%. The score is not convex in P&L rank. Ranking up on return from the median to the top decile may be worth some fraction of 25 points [G], while losing the 30% rubric credit for a visibly reckless approach can cost more.
- The ruin penalty is explicit: kill switch at 4% drawdown, daily loss stop 1%, 40% per-ticker cap.
- We do not observe the leaderboard score in real time. The team's rank is unknown; "ahead" and "behind" must be defined by the team's own NAV path, not rank. The only objective state variable is cumulative return and drawdown on the team's own account. [I]
- The top 10 shortlist then a rubric: **the shortlist cut is probably the binding event**. To get into the top 10 you need a respectable return-adjusted number and a complete submission, not the maximum.

Rules that follow:
1. Never raise total risk when behind. Rotate the same total risk budget toward convexity (defined-loss long options) and away from stop-dependent equity.
2. When ahead, cut risk by half and bank the lead. Max drawdown is measured from the peak, so after a +2% run one -1% day costs 1% of drawdown and leaves +1% total: return/DD falls from infinity to about 1.0 (case A' in 2.4: total +1.0%, DD 1.0%). Fewer trades after a lead protects every ratio metric and the rubric.
3. Stand-down rule: once cumulative return reaches +1.5% (the same "ahead" threshold used in Section 9), or one day exceeds the 1% stop, halve the risk budget and say so in the log. Document it as a drawdown response. Full card in Section 12.

### 4.1 The other branch: if the top-10 cut is on the trading metric alone

Nothing I fetched says what the shortlist is ranked on ("not published"). Two readings:

- **Composite cut (assumed above).** Concave in variance; never raise total risk when behind.
- **Cut on the risk-adjusted metric alone, then a panel scores the rubric.** Then the 25% line acts as a gate: a team clearly below the cut line on the metric never reaches the panel, and the payoff to the metric is convex around the cut. Only here would raising variance be rational (the Brown-Harlow-Starks logic that a trailing entrant gains from variance when only top ranks pay). The unknowns are the cut's location and our rank; neither is observable, and the leaderboard mechanism is not published.

What I would do under that branch: keep the **same total stress budget** and the 4% kill switch, and rotate further toward capped-loss convexity (long options, up to the 35% sleeve in the Behind row), which raises the right tail without adding unbounded loss. Do not add short premium, leverage or naked exposure. This is a conditional plan and it is a guess [G] that it beats staying put; no source I opened quantifies it for a six-day contest.
4. Do not chase lottery payoffs (far OTM 0DTE) when behind: Beckmeyer, Branger, Gayda, "Retail Traders Love 0DTE Options... But Should They?" (SSRN 4404704, March 2023), via search summaries [S-snip]: retail lost about 70 million dollars in aggregate on 0DTE SPX options, January 2021 to February 2023, with the average daily net loss rising from 184,000 to 358,000 dollars after daily expirations began in May 2022; attributed to ignoring option expensiveness.

---

## 5. Sizing

### 5.1 Fractional Kelly and volatility targeting

- Fractional Kelly: under a diffusion model, the full-Kelly path has about a 50% chance of a 50% drawdown, half-Kelly about 12.5%, giving up about 25% of growth [S-snip, PMC summary of MacLean-Thorp-Ziemba, Quantitative Finance 2010; figures unverified against the paper]. Crane's critique: with an overestimated edge, fractional Kelly does not protect you [S-snip]. Estimates of the edge in the existing legs come from published backtests (Zarattini et al., Gao et al.), not from this account, so the edge is uncertain by a large factor. Use **at most one quarter Kelly** of the claimed edge. [I]
- The existing rule (0.25% of equity risked per trade) with 15% position cap is already conservative. Keep it.
- Volatility targeting (Moreira and Muir, "Volatility-Managed Portfolios", Journal of Finance 72(4) 2017, via search summaries [S-snip]: scaling exposure by inverse prior realised variance raised Sharpe ratios across factors at monthly horizon). Daily-scale evidence not found by me. Use it as a rule for the sleeves: scale position size by the ratio of target daily vol to the trailing realised vol of the leg (for example 5-day realised vol of the underlying's 15-minute returns). Suggested target for the total book: 0.4% to 0.6% daily SD, so the 1% daily stop is about 2 sigma and trips on roughly 1 day in 40 to 1 day in 20 under fat tails. [G]
- Correlation: ORB longs on gap-up names are mostly long market beta; SPY last-half-hour momentum is also market. In a selloff the legs correlate near 1. Budget the risk on a stress basis (sum of stop losses), not a diversified basis.

### 5.2 How many independent bets per day are needed

Fundamental-law style (calc): with k independent equal-risk bets per day, each with per-bet Sharpe s_b (mean over SD of one bet's P&L), the daily Sharpe is s_b sqrt(k) and the t-stat over n days is s_b sqrt(k n). For t >= 1.64:

| per-bet SR | k per day, 6 days | k per day, 8 days |
|---|---|---|
| 0.05 | 179 | 134 |
| 0.10 | 45 | 34 |
| 0.15 | 20 | 15 |

For t >= 1.0: 17 and 12 bets a day at per-bet SR 0.10. Realistic independent bets per day here: SPY momentum 1, ORB names maybe 3 to 8 but correlated (so effective 2 to 4), option sleeve 1. So k is about 4 to 6, not 15 to 45. **A statistically significant six-day Sharpe is out of reach; do not size up to get it.** The 200-orders-a-day limit is not the constraint; independence and edge per bet are.

### 5.3 Fees on small positions (calc, handbook fees)

- Stock round trip $1.98: 9.9 bp of a $2,000 position, 4.0 bp of $5,000, 1.3 bp of $15,000, 0.5 bp of $40,000 (excludes the $0.000166 per share sold). Against $250 risk per trade it is under 1% of risk. Fine. Avoid positions below about $3,000 in stock legs.
- Options: about $0.97 per contract per side, minimum order about $2.31. One contract round trip is $4.62 (calc); 10 contracts $19.36. As a share of premium, round trip: $0.20 premium 9.7% (23% at one contract), $0.50 3.9%, $1.00 1.9%, $2.00 1.0%, $5.00 0.4%. Add the bid-ask spread, which is not published for the sim and which I could not measure (no market data access in this slice). Single premium floor used throughout this report: **$1.00 per share (a $100 contract), a spread no wider than about 5% of premium, and a total order of at least $150 of premium** so the round-trip fee stays near or below 3%. [I] Quick check of whether an ATM SPY option clears the floor at 15:30 ET (calc, rule of thumb P about 0.4 x S x IV x sqrt(T), assumed SPY 600 to 700 and IV 12% to 16%, **not measured**): 0DTE with 30 minutes left is about $0.50 to $0.78, which fails the floor; 1DTE is about $1.88 to $2.93, which clears it. I cannot confirm real quotes; fallback is a 1DTE contract, bought and sold within the session (flat by 15:50).
- Per-contract fees penalise cheap far OTM lottery options and favour liquid ATM or near-ATM contracts on SPY, QQQ and large caps.

---

## 6. Long options as convexity inside a risk-adjusted score

Mechanics: loss is capped at the premium, so a stop overshoot cannot occur; the trade-off is theta plus the premium over fair value (spread, variance risk premium) plus fees.

Illustrative MC, 6 days, my parameters [G]:
- Equity edge: normal, mean +0.10%, SD 0.60% a day. Mean total +0.59%, 5th/50th/95th percentile -1.83/+0.57/+3.03, median max DD 0.84%, 95th percentile max DD 2.28%.
- Long option sleeve: 12% daily chance of +2.0%, otherwise -0.30%. Mean total -0.15%, percentiles -1.79/+0.48/+2.80, median max DD 1.49%, 95th 1.79%.
- Short premium: 5% chance of -4.0%, otherwise +0.20%. Mean -0.05%, P(no loss) 74%, Sharpe undefined 74% of the time, 95th percentile max DD 4.0%.
- Mix 50% equity, 25% short premium, 25% long option (for contrast): mean +0.25%, 95th DD 1.83%, P(no down day) 2.9% (so it does not keep a clean record). Short premium offsets the long option's bleed in the mean, nothing more. The point of the table is the shape, not the numbers.

Where long options are a net gain:

| Metric | Long option vs stop-based equity | Why |
|---|---|---|
| Sortino (MAR 0) | Gain only if option losses are fewer or smaller than stopped-out equity losses; bleed days each count as downside | Flat days are neutral; a theta-bleeding day is negative. Prefer entering only on a trigger, not every day |
| Max DD / Calmar / return over DD | **Net gain when stop overshoot or gap is likely** | Capped loss per trade; the worst day is bounded by premium. But consecutive no-hit days accumulate into drawdown (C2: -2.4% over 8 days) |
| Sharpe | Not a gain on average | Same or higher SD, lower mean (premium paid is negative carry). A gain only through reducing realised SD on tail days |
| Total return only | Net gain only with positive skew winning on the sample | Convexity lifts the 95th percentile and lowers the median |
| Rubric (30%) | **Gain** | "Defined risk per trade" is the cleanest answer to "robust risk controls" and to polled-stop overshoot |

Best use: **express one existing signal as a long option instead of stock where the stop would be hardest to honour**. Candidate: the SPY last-half-hour momentum leg, because it trades 15:30 to 15:50 and SPY options are the most liquid, so spread and fee cost are low relative to premium. [I] That is a structure choice, not an additional bet, so it adds no new risk budget. Per-contract fee at about 2% of a $1 premium round trip is acceptable only above about $1.00.

Avoid: far OTM weeklies as "lottery tickets", multi-day holds (all positions must be flat by 15:50), any option with premium under the $1.00 floor (this also rules out ATM SPY 0DTE at 15:30, see 5.3; use 1DTE).

---

## 7. Protective overlays on an intraday-flat book

- The book goes flat by 15:50 and holds cash overnight, so the window the hedge would protect is a few hours inside the session. Overnight gap risk, the main reason to buy index puts, is zero. [I]
- The legs are not uniformly long: the ORB leg goes long or short with each stock's breakout and the SPY leg is long or short by momentum sign. Net beta oscillates around zero. A permanent SPY put therefore hedges nothing most of the time and pays theta daily: a 0DTE ATM SPY put costs a few tenths of a percent of notional in premium [G, not measured], plus at least $4.62 round trip for one contract. On a book with 0.4% to 0.6% daily SD, that bleed is of the order of the whole expected profit.
- A collar (sell the call as well) on an intraday-flat book adds short-convexity exposure and a financing-neutral cost but also caps the ORB winners. No evidence it lowers daily vol more than simply reducing size. [I]
- A hedge that does reduce daily volatility cheaply: **a beta hedge with SPY shares** sized from the net beta of open legs, rechecked at each 15-minute poll when the net beta exceeds a threshold (for example net beta-adjusted exposure above 25% of equity). Cost $0.99 per order, no theta, ability to flatten. Its trade-off: it also removes the market beta that makes gap-up ORB longs work on up days; this lowers SD and also expected return. Under return/DD it is a gain, under raw return a cost. [I]
- A long put is justified only if the book can **hold a concentrated loss it cannot exit**, for example a position in a name that halts. Not this design. Better control: per-ticker cap 40% is already high; the existing 15% position cap is the right control, and a cap on concentrated gross in one sector.
- Verdict: a small SPY put or collar is pointless for the equity legs; use sizing, the daily loss stop, the kill switch and an optional share beta hedge.

---

## 8. Deliverable 1: decision table, metric under assumption versus best portfolio shape

| Assumed scoring | Best portfolio shape (what wins) | What to avoid | Robustness for us |
|---|---|---|---|
| Total P/L% only (the native Moomoo contest ranking) | Concentrated high-variance long-convexity (big option bets) | Cash, hedges | Not the stated criterion; only partly relevant (25% weight, not winner-takes-all) |
| Daily Sharpe on NAV, n=6 to 8 | Many small independent bets and a clean record; short premium wins if no tail (zero SD may give inf or NaN) | One large outlier day; cash (NaN) | Statistically noise (SE about 5.6); do not rely |
| Sortino, MAR 0 | Few trades, only A+ setups, flat days are free; no bleed days | Daily theta bleed; many small stop-outs | Good for the equity legs with strict entries |
| Max drawdown or Calmar, return over max DD | Capped loss per trade, front-load then stand down; defined-risk | Stop overshoot, naked shorts, repeated bleeding option days | Strong case for defined-risk options and a lock-in rule |
| Volatility only (low SD wins) | Cash with token trades | Anything with large day swings | Cash is NaN or zero-score on ratios; not winnable alone |
| MPPM or log-utility (rho 2 to 3) | Highest mean with no tail day; punishes tails only | Short tails, big losing days | Same as total return at +-1% days; clean book fine |
| Cut for the top 10 on the trading metric alone, then rubric (shortlist basis not published) | Convex payoff near the cut: same stress budget, more capped-loss convexity (long options) if clearly behind; never naked short or leverage | Raising total risk; short tails | Conditional plan, mechanism not published, Section 4.1 |
| Rubric panel reading the risk report (30% plus part of 25%) | Defined invalidation, documented limits, drawdown responses, kill switch fires correctly, honest metrics with their standard errors | Hidden tail risk (naked shorts), unexplained sizing, unreplayable decisions | Where most of the score is |
| Intraday-snapshot equity curve (15-min NAV) | Smooth sleeves; low turnover | Long options marked to model at wide spreads; whipsaw | Long option marks can look volatile; unknown |

Robust choice across rows: **a mostly equity-leg book with a halved risk budget when ahead, a small long-option convex sleeve with loss capped at the premium, no short premium, and an explicit stand-down rule.**

---

## 9. Deliverable 2: risk budget split

Unit: share of the **daily stress-loss budget** (the sum of stop or premium losses assuming the legs fail together), not notional. Daily stop is 1% of equity; kill switch at 4% drawdown; per-trade risk 0.25%. "Cash" means unused budget (flat), not a position.

State definitions use the team's own NAV on the account: cumulative return since 17 Nov and the current drawdown from the peak close. [I] The ahead threshold is arbitrary; the table shows the logic.

| State | Equity legs (ORB + SPY momentum) | Long-option directional | Short premium | Cash (unused budget) | Total stress budget |
|---|---|---|---|---|---|
| **Ahead** (cum >= +1.5% and DD < 0.5%) | 70% (0.35% of equity) | 0% (a $75 premium budget cannot fund one $150+ order, so no option trade) | 0% | 30% | 0.5% of equity (halved) |
| **Level** (cum between -1.0% and +1.5%) | 70% (0.70%) | 25% (0.25% = $250 of premium: one 1DTE SPY contract at about $1.9 to $2.5) | 0% | 5% | 1.0% of equity (the daily stop) |
| **Behind** (cum <= -1.0%, DD < 3%) | 55% (0.55%) | 35% (0.35% = $350: one or two 1DTE contracts at $1.2 to $2.5 each, total at most $350) | 0% | 10% | 1.0% (not raised) |
| **Deep drawdown** (DD >= 3%) | 0% | 0% | 0% | 100% | Kill-switch path: flat, report |

Reasoning:
- Premium budgets are dollars at risk, not notional: premium is the whole loss. At $100,000 equity the sleeve budgets are $0, $250 and $350. One qualifying order (premium floor $1.00, order at least $150) uses most of it, so the sleeve is one trade a day at most. The 25% and 35% shares are therefore ceilings on one contract-sized order, and any unfunded remainder goes to cash.
- Ahead: ratio metrics collapse on one bad day (Section 2.2), return/DD is capped by the peak, and the rubric credits a visible drawdown response. Halve the budget and go quiet. No option sleeve (it cannot be funded at the halved budget); equity legs keep their per-trade 0.25% risk but at most one or two concurrent trades.
- Level: the default. Equity legs are the thesis; the long-option sleeve converts one signal's loss into a known premium. Short premium is 0% by default. An optional 0.05% ($50 max loss) defined-risk vertical cannot clear the fee floor (a two-leg vertical costs at least about $9.2 round trip in fees for one contract per leg, 18% of a $50 loss budget), so I recommend none; this answers the "short premium" row of the brief with zero.
- Behind: do not raise total risk (ruin penalty and rubric penalty are convex, Section 4). Shift from stop-dependent equity toward the capped-loss long option so a fast move cannot overshoot, at the price of theta. The long-option share caps at 35% because a no-hit day sequence gives a drawdown from pure bleed (C2).
- Short premium is 0% in all states except the level-case token slice, because the expected score gain over the steady equity record is near zero (MPPM, Section 3) and the tail breaches every control.
- Fees and minimum order size: premium at or above $1.00, order total at least $150, fee near or below 3% round trip; below that, skip the trade. [I]

---

## 10. Deliverable 3: what judges mark up under "strategy and risk design" (30%)

From the rubric wording: "A clear trading thesis and edge, defined conditions that invalidate the strategy, and robust risk controls, including position limits, drawdown responses, and kill switches". Properties that would score, with the reason [I]:

1. **One-sentence thesis per leg with the named source of edge** and a stated horizon (ORB on stocks in play: Zarattini et al. SFI 24-98; SPY last-half-hour momentum: Gao et al.). Each tied to a rule.
2. **Invalidation conditions written as measurable triggers**, per leg and for the whole book: for example leg expectancy below a threshold over N trades, realised slippage above X, relative volume filter failing, VIX regime change. And what the system does (pause the leg).
3. **Defined risk per trade** and per day: per-trade risk 0.25%, position cap 15%, gross cap 100%, daily stop 1%, 40% per ticker limit respected, all positions flat by 15:50. Visible in logs.
4. **Drawdown responses as a ladder, not just a kill switch**: halve size at -1%, flat for the day at the daily stop, flat and stand down at -3%, kill switch at -4%. And the lock-in rule when ahead.
5. **Kill switch tested and logged**: show at least one dry-run or a replayed day where it fires. Not just coded.
6. **Honest treatment of stop limitations**: no resting stops, 15-minute polling, so use defined-loss instruments where a stop cannot be honoured. State the overshoot and how it is budgeted.
7. **Defined-risk instruments only**: no naked short option, no margin-dependent tail, no overnight holds.
8. **Correlation-aware budget**: stress sum of stops, not a diversified assumption.
9. **Cost model**: fees per trade, a minimum edge per trade after fees, a minimum premium for options.
10. **Statistical honesty**: report Sharpe with its standard error and the sample size; say a 6-day record cannot prove an edge; cite the evidence source instead. Judges can distinguish this from an unexplained high Sharpe.
11. **No performance-measure gaming**: say explicitly that no short-volatility sleeve was used, citing Goetzmann et al.; report max drawdown, worst day and return over max drawdown.
12. **Determinism and replay**: scripts, pinned versions, decision logs and fills (handbook 8.2 "judges replay your runs"). A rule that fires the same way twice.
13. **Role separation**: a risk auditor agent writing the daily drawdown report (handbook 8.2 suggests it).
14. **Sizing logic**: fractional Kelly or volatility targeting with the formula stated.
15. **Post-mortem per day** tying outcomes to rules, including losses, without rewriting thresholds after the fact.

---

## 11. Gaps and caveats

- The formula and the use of the top 10 cut are unknown. The "5 winners" versus "top 10" discrepancy is not resolved.
- I did not open: Lo 2002 full text (Berkeley PDF connection refused), Taylor 2003 full text, Genakos and Pagliero (403), Benzinga rules (403), Beckmeyer et al. full text, MacLean-Thorp-Ziemba full text, Moreira-Muir full text, Bondarenko full text, Bailey and Lopez de Prado full text. Those items are labelled [S-snip].
- No calendar claims for 19 to 27 Nov were needed in this slice; none are made.
- All Monte Carlo parameters are my guesses; they illustrate payoff shapes, not forecasts.
- Option bid-ask spreads, the real premium of SPY 0DTE or 1DTE contracts, and the variance risk premium over a six-day window were not measured. I had no market data access (research only, Moomoo tools forbidden).

---

## 12. Candidate cards (the three concrete recommendations), ranked

Ranking by expected benefit to the score per unit of build effort and risk: 1) lock-in and stand-down ladder, 2) SPY leg expressed as a long 1DTE option, 3) SPY-share beta hedge. None is a new alpha source; all are risk-shape changes to existing legs. Sources: the statistics and tournament material cited above; no source measures these specific rules over a six-day contest. Every number below is a design choice [G] to be reviewed.

### 12.1 Lock-in and stand-down ladder (rank 1)

- Thesis: ratio metrics and the rubric reward a protected lead; one bad day dominates an 8-observation record (Section 2.2, calc).
- Rules (15-minute poll, deterministic script, inputs: account NAV from the position and account tools, prior closes stored in the log):
  - Let C = cumulative return since 17 Nov on the previous close, D = drawdown from the peak close, d = today's P&L as a fraction of the open NAV.
  - If C >= +1.5% and D < 0.5%: set the day's stress budget to 0.5% of equity; no new option sleeve; at most two concurrent equity trades.
  - If d <= -1.0% (daily stop): close all, no new entries until next session.
  - If D >= 3.0%: close all, flat, produce the report (pre-kill-switch stand-down).
  - If D >= 4.0%: kill switch (existing).
  - If C <= -1.0% and D < 3.0%: keep total 1.0%, allow the option sleeve at the 35% ceiling.
- Source: Section 4 (Brown-Harlow-Starks, Boyle-Shapira summaries) and Section 2.2; the thresholds are guesses.
- Cost: no extra orders; one account read per poll.
- Feasibility: fully deterministic, stdlib; needs the previous close NAV persisted (state file or the dashboard store).
- Failure mode: stands down at +1.5% on a team that would have compounded to a larger lead; costs upside under a pure total-return metric.
- Invalidation: if the organisers state the metric is total P/L only, remove the halving; if a drawdown of 3% is reached within the first 3 sessions the ladder should have fired earlier.

### 12.2 SPY last-half-hour leg expressed as a long 1DTE ATM option (rank 2)

- Thesis: the same momentum signal with a loss capped at the premium removes stop overshoot, the main weakness of 15-minute polling (Sections 6 and the system constraints in CONTEXT.md).
- Rules: at the leg's existing entry time and signal sign (long if up, short if down), buy 1 ATM SPY option with expiry the next trading day (call for long signal, put for short) if (a) premium >= $1.00 and total <= the sleeve's premium budget ($250 Level, $350 Behind, none if Ahead), (b) spread <= 5% of mid; sell at the leg's exit or at 15:50 ET, whichever first. If a premium of at least $1.00 is not available, skip and use shares as before.
- Evidence: the long-option versus stock-stop comparison is my MC (Section 6, parameters [G]); the Beckmeyer et al. 0DTE result (search summary [S-snip]) is the warning that short-dated retail option buys lose on average when expensiveness is ignored. No source tests this exact rule. The 1DTE price range is a rule-of-thumb calc, not a quote.
- Cost: one contract round trip about $4.62 plus half the spread (not measured); about 2% of a $2.20 premium. Two to three contracts at most.
- Feasibility: needs `quote_option_chain` and `quote_option_expiration_date`, plus a market or limit order; the 15-minute poll fits a 20-minute hold only if the entry is right at the poll; the exit must be scheduled with a hard 15:50 flatten. Partial fills are unlikely at 1 to 3 contracts.
- Failure mode: theta and spread on a small move; the signal being right by a small amount is a loss after fees. Expected value on the leg falls by the option's cost over the shares version. If the polled exit is late, the option can lose most of its premium before 15:50, which is its capped loss.
- Invalidation: after two sessions, if the fee plus spread exceeds half of the leg's average gross win, revert to shares.

### 12.3 Beta hedge with SPY shares on the equity legs (rank 3)

- Thesis: the ORB legs are correlated through market beta; a share hedge lowers daily SD for $0.99 an order with no theta (Section 7).
- Rules: at each poll, net_beta_exposure = sum over open equity positions of (signed notional x beta to SPY, beta from the trailing 20-day daily returns, default 1.0). If abs(net_beta_exposure) > 25% of NAV, trade SPY shares to bring it to 10%; unwind when positions close; flat by 15:50.
- Source: none opened for this specific rule; Moreira-Muir summary only motivates scaling exposure by realised volatility [S-snip].
- Cost: $1.98 per round trip per hedge on SPY ($0.99 per order), under 1 bp of a $15,000 hedge; slippage not measured.
- Feasibility: needs betas (not available intraday from Moomoo history in this slice; I did not check the tools) and a SPY quote; if betas are unavailable use 1.0.
- Failure mode: it hedges away the beta that makes gap-up longs work, lowering expected return; can create a SPY position that conflicts with the SPY momentum leg's sign, netting both to nothing. Needs a netting rule with the SPY leg.
- Invalidation: if the net of the two SPY legs is below 10% of the hedge more than half the time, drop it. Marginal; I would skip it unless the equity legs show correlated stop-outs in the first two sessions.
