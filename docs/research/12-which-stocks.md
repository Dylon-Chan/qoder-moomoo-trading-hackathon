# 12. Which stocks to trade, and how the pre-market scout should find them

STATUS: ISSUES

Why ISSUES: the one result I could verify end to end (opening-bar relative volume predicts ORB profit) is solid. Nothing I opened shows that any pre-open field (pre-market move, pre-market volume, market cap, sector, 52-week range) predicts opening relative volume or breakout profit. The pre-market score in section 5 is therefore built from that sourced link plus practitioner rules, and every term is labelled inferred or practitioner. Several academic items are secondhand (search summaries or CXO Advisory summaries). Earnings dates come from Nasdaq's calendar feed, whose times are projections, with a minority confirmed by company notices seen only through search summaries.

Labels: [S] I opened the page or PDF and the number is there. [S2] secondhand: search summary or a third-party summary of the paper. [I] my inference. [G] guess. "Not found" means I looked.

Files: this report; calendar pull `/private/tmp/claude-502/-Users-cdg0001108-Documents-ws/98a78d0e-5733-493e-aa6c-1278435ede21/scratchpad/swarm2/w12/earnings_calendar_nasdaq_2026-11-17_to_27.json`; prototype scorer `.../swarm2/w12/rank_v2.py` (smoke-tested on synthetic data only, not wired into the repo).

---

## 0. Findings that change what the system does

1. **The sourced predictor is opening relative volume, and it is measured after the open.** In the main paper, 5-minute ORB trades had average PnL of -0.02R when the opening 5-minute volume was below 100% of its 14-day average, +0.08R above 100%, and +0.38R above 30x (net of commissions; Figure 4 text). [S] https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content (PDF opened, text extracted). The paper never uses a pre-market signal. A pre-open scout can only be a candidate generator; the real filter is the 09:46 relative-volume check the system already does. Day 2's 5 of 20 means the candidate generator is weak, not that the filter failed.
2. **Unit trap.** The paper's R is 10% of 14-day ATR, on a 5-minute range. The live system uses a 15-minute range and a 0.5 x ATR stop. The +0.08R and +0.38R figures do not transfer in size. For the 15-minute range the paper gives only portfolio statistics: IRR 17.4%, Sharpe 1.43, against 41.6% and 2.81 for the 5-minute version, 2.3% and 0.21 for 30 minutes, 4.1% and 0.40 for 60 minutes (Table 3). [S] same PDF. Any per-trade translation to the live parameters would be [I]; I make none.
3. **Day 2's semiconductor-heavy list has a likely cause that is not a bug in the ranking maths alone.** Nasdaq's feed shows NVDA reporting on 17 Nov with a +8.5% EPS surprise (feed: eps 2.68). [S] `api.nasdaq.com/api/calendar/earnings?date=2026-11-17` (pulled by curl). The earlier worker's note says NVDA reported after the close on 17 Nov ([S2], via 04-events-calendar.md). If so, 18 Nov (day 2) was the NVDA reaction day and the semis moved as a group. That is [I], but it fits the pattern: a sector-wide move on one stock's news gives many correlated names with high pre-market volume, and the score has no sector-relative term. The score also divides by market cap, which does not remove the always-busy names (see section 5). I did not find the day 1 and day 2 watchlists or logged opening relative volumes anywhere in the repo (searched config, schedules, tests, skills; state lives in the cloud agents), so I could not back-test old versus new score. A shadow log is specified in section 5.
4. **The repo already blocks shorts after a 10% day drop** (`short_block_day_drop_pct: 0.1` in `config/strategy.json`), which is the SEC Rule 201 trigger. Good. See section 2.

---

## 1. What predicts intraday continuation after the open

### 1.1 Opening relative volume (the strongest, sourced)

- Result and numbers above. Stocks in play are defined by the authors as names with unusual activity, mostly from fundamental news; their catalyst list leads with earnings reports, then warnings, surprises, FDA outcomes, M&A, partnerships, contract wins, restructurings, splits/buybacks, and key technical breaks. The authors add that a catalyst is necessary but not sufficient: if the market has already priced it, volume stays normal and the stock is not in play. [S] same PDF.
- Top-20 by opening relative volume, price above $5, 14-day average volume at least 1M, ATR at least $0.50: net total return 1,637%, IRR 41.6%, Sharpe 2.81, alpha 35.8%, 2016-2023, $0.0035 per share commission, no spread or slippage modelled; base strategy without the volume filter earned 3.2% IRR, Sharpe 0.48. [S] same PDF, Tables 1 and 2.
- What the paper does **not** report (all "not reported", not guessed): long versus short split; any market-cap, price-level or sector split; any earnings-day versus non-earnings-day split (the authors list the role of news and earnings as future work); year-by-year decay. Hit rate 48.4%.
- Independent check of the equity version: a QuantConnect replication reports Sharpe 2.237 [S2, search summary], and the same thread has commenters raising overfitting concerns [S2]. Not opened in full.
- Tables 4 and 5 (best and worst tickers by cumulative R) are in-sample, ticker-level, and extreme-of-distribution picks out of about 7,000 names, so partly noise. They do show semis (NVDA, AMD, LRCX, ASML) and TSLA among the best, so "semis" are not bad per se [S]. They also show a cluster of retail and apparel earnings reporters among the worst (ROST, BJ, URBN, ANF, GPS, AEO, SKX, KMX across timeframes) and slow industrial/energy/utility names (CSX, CNP, WMB, TRGP, CMC) [S]. I do not build a blacklist from this. It is a mild warning for the 24 Nov retail reporters, which match the worst-list pattern.

### 1.2 Pre-market volume and pre-market move

- Aziz's own scanner (Bear Bull Traders "Gappers Watch List"): price $5 to $250, volume today at least 50k shares (100k on busy days), ATR at least $0.50, price up or down at least 2% from the previous close. [S] https://bearbulltraders.com/docs/TI_Settings.pdf (PDF opened, text extracted; the document warns it may not match live scanners). Practitioner, not a study.
- SMB (Bellafiore): relative volume below 1 is not in play and he may skip it; above 2 is in play; 5 and above is very in play; above 3 gives him confidence to size up. His RVOL is volume so far versus normal volume at the same time of day; the article does not discuss pre-market RVOL. [S] https://www.smbtraining.com/blog/relative-volume-rvol-defined-and-how-we-use-it. The Playbook "Super Stocks In Play" rule of plus or minus 3% on increased pre-market volume is quoted in a search summary [S2].
- Trade Ideas' own explainer gives no numbers, only catalyst, relative volume at the same time of day, liquidity, and a focus list of three to ten names. [S] https://www.trade-ideas.com/learning-center/market-events/how-traders-find-stocks-in-play/
- Academic link from pre-market volume to opening relative volume or to continuation: **not found.** The extended-hours literature I surfaced (Barclay and Hendershott on after-hours price discovery, a JFQA study of S&P 500 earnings releases in after-hours trading, Kelley and Tetlock on informed share of volume rising 3.6% to 11.4% in 2001-2010) says pre-open trading carries information [S2], not that it predicts the next hour.
- Finviz and Trade Ideas "scanner studies": not found (no published backtest by gap and volume bucket).

### 1.3 Overnight gap, continuation versus fade, with and without news

**Evidence pointing to reversal after attention-driven gaps (this argues against buying gap-ups at the open):**
- Berkman, Koch, Tuttle, Zhang, JFQA 2012, "Paying attention: overnight returns and the hidden cost of buying at the open". Overnight gains reverse during the day; strongest in stocks that recently drew retail attention, in hard-to-value and costly-to-arbitrage stocks, and in high-sentiment periods; the implicit cost to retail buyers at the open often exceeds the effective half spread. [S] Cambridge abstract page (opened; paywalled body) https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/paying-attention-overnight-returns-and-the-hidden-cost-of-buying-at-the-open/F9AAD159B512C651F09D5D52011D88E0. Magnitudes come from CXO's summary [S2] https://www.cxoadvisory.com/calendar-effects/the-lure-of-trading-at-the-open/ : 3,000 largest US stocks 1996-2008; all stocks average overnight +0.1% reversed by about -0.07% in the day; high retail attention and low institutional ownership +0.2% to +0.3% overnight and -0.2% to -0.4% intraday; hard-to-arbitrage (illiquid, high short interest) +0.4% to +0.6% and -0.4% to -0.7%; effects more than twice as large in high-sentiment months; statistically strong mainly in the first hour; weakened after decimalisation (2001) and algorithmic trading growth (2005); data end 2008, so may not describe now.
- Lou, Polk, Skouras, "A Tug of War", JFE 2019. All of the abnormal return of momentum strategies accrues overnight and reverses (in part) intraday for the same names; the effects are stronger for large-cap and high-price stocks; the conditional overnight-intraday spread varies by about 2% per month. [S] NBER draft PDF opened (March 2015 version): https://conference.nber.org/conf_papers/f78239/f78239.pdf . This is a monthly-horizon cross-sectional result, not a statement about a single large gap.
- CXO summaries of overnight-intraday work in individual stocks [S2] https://www.cxoadvisory.com/guides/intraday-overnight/ : overnight returns correlate -0.22 with the next day's return (1994-2005), strongest in small caps; "Recent Overnight-Intraday Stock Return Correlations" (2018) finds the reversal weakened over 2011-2017, disappearing among S&P 500 stocks but persisting in smaller stocks; an overnight-versus-intraday reversal strategy earned 1.68% versus 0.33% average daily gross return in 1993-2014 (gross, and cost drag likely severe).
- Earnings-specific: Liu, Hope, Hu (J. Corporate Finance 2023) find intraday trades against the overnight earnings reaction, but that is China [S2]; an investor-attention working paper finds intraday returns correct overnight pressure after large negative surprises, stronger in small stocks with low institutional ownership [S2]; Chan and Marsh report overnight drift after extreme earnings misses [S2]. None of these measures the first session after an after-close US report for liquid names, so applicability is unproven.

**Evidence pointing to continuation:**
- Savor, JFE 2012. Price shocks accompanied by analyst information drift; shocks without information reverse. [S2] abstract summary (Penn repository 403, core.ac.uk 403, so unopened). Horizon is days and weeks, not the first hour. https://ideas.repec.org/a/eee/jfinec/v106y2012i3p635-659.html
- Heston, Korajczyk, Sadka, JF 2010: returns at the same half-hour of the day continue on following days; the opening half-hour long-short spread at a one-day lag was over 11 bp, the closing half-hour over 8 bp, midday about 1.75 bp; short-lag strategies (lags 1 to 12 half-hours) lose over 8 bp at the open, i.e. reversal; the authors state the strategies do not pay after the bid-ask spread. [S] https://ar5iv.arxiv.org/html/1005.3535 (opened). This is a periodicity result, not a gap-continuation result.
- Gao, Han, Li, Zhou (JFE 2018): first half-hour return predicts the last half-hour return, for the market index. [S2] https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 . For individual stocks the evidence is mixed: a Hull working paper finds stock-level continuation, a Notre Dame paper finds the opposite sign (an "end-of-day reversal"), per a search summary only [S2]. CXO lists "Intraday Stock Price Momentum and Reversal Trading": extreme morning winners and losers both earned positive 15:30-16:00 returns [S2].
- Analyst changes: Womack (1996) drift of about a month after upgrades and up to six months after downgrades [S2]; one paper reports 30-minute announcement returns of +1.83% for upgrades and -2.10% for downgrades and says most of the adjustment happens within minutes [S2]. Implication [I]: by the 09:47 first entry cycle the analyst move has already happened.
- Post-earnings drift (PEAD): Martineau (CFR 2022) finds it gone for non-microcaps since 2006 [S2]; two 2025 papers argue it is alive, and a reply says the result depends on microcaps (about 3% of market value; t-stat falls from 2.18 to 1.43 when they are excluded) [S] https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again (opened). All of this is multi-day. Intraday continuation after the first post-earnings session, by surprise sign: **not found.**

**Reading the evidence together [I]:** gap direction is not trade direction. The system takes direction from the opening 15-minute bar, not the gap, which is the right design: a gap-up with a red opening bar is an ORB short, consistent with the reversal literature, and that path has never run live. The reversal literature says the damage is concentrated in the first hour and in small, hard-to-arbitrage, high-attention names with no fundamental news. That is exactly the window and the kind of name to be careful with, so keep the market-cap floor higher than $500M and demand stronger volume where there is no catalyst (section 5).

### 1.4 The rest of the list

| Factor | What I found | Status |
|---|---|---|
| Earnings day (first session after) | In the paper's catalyst list; no earnings-versus-other ORB split anywhere; no surprise-sign study of intraday continuation | not found. Practitioner blogs conflict (earlier worker's note) |
| Guidance, pre-announcements | In the paper's catalyst list; no data | not found |
| M&A | Cash-deal targets are pinned near the offer and lose volatility (New York Fed staff report) | [S2] https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr761.pdf |
| FDA and binary news | Paper lists as catalyst; binary outcomes gap past any stop | [I] |
| Index inclusion | Not researched | not found |
| Short interest and float (low-float squeeze) | Schultz (JFQA 2024): squeezes are rare and on average subside within seven trading days [S2]; low-float momentum "generally fades on day 2 or 3" is trader-forum only [S2]; Aziz's low-float bull-flag scan needs float under 10M, price $1 to $10, which the competition rules (market cap at least $500M, no stock under $1) and the system's $5 floor largely exclude [S] BBT doc | squeezes not a fit here |
| Price level | Paper floor $5; Aziz $5 to $250; Lou et al. say momentum overnight/intraday effects stronger for high-price stocks [S] | no intraday evidence on a $10 floor; my $10 floor is [I] |
| Market-cap bucket | Berkman: reversal strongest in hard-to-arbitrage names [S2]; CXO: overnight-intraday reversal gone among S&P 500 names, persists in smaller ones [S2]. No ORB-by-cap split in the paper | not found for ORB; floor of $1B is [I] |
| Sector-wide versus stock-specific | Savor: info-driven moves drift, no-info moves reverse [S2]. Nothing on ORB by sector | not found; sector-relative gap is [I] |
| 52-week range | No intraday evidence found | not found. Log it, do not score it |

---

## 2. Long versus short asymmetry, and practical shorting

- **Evidence on breakouts:** the main paper does not split long and short [S]. The QQQ/TQQQ paper reports 51% long and 49% short of 1,795 trades and no PnL split [S] https://wealth-lab.com/api/discussion/download/pdf/6590-ORB-Strategy-pdf (PDF extracted). I found no study of ORB long versus short expectancy in single stocks. **Not found.**
- Engelberg, Reed, Ringgenberg (JFE 2012): news events occur on 22% of days but those days produce over 45% of short sellers' profit; the edge is mainly processing public information, with weak evidence of anticipating news. [S2] search summary. [I] implication: shorts on news-driven weakness (earnings-down gaps) are where the literature says shorting pays, and shorting a "no news" gap-up that turns red matches Berkman and Savor.
- **SEC Rule 201 (alternative uptick rule):** if a stock falls at least 10% in one day from the prior day's close, short sales at or below the national best bid are prohibited for the rest of that day and the following day. [S] the SEC adopting release text (PDF opened and extracted, passages on the 10% intraday decline from the prior close and the bid test) https://www.sec.gov/files/rules/final/2010/34-61595.pdf and the duration (rest of the day and next day) at https://www.sec.gov/investor/pubs/regsho.htm (opened). The system's `short_block_day_drop_pct: 0.1` blocks these entirely, which is conservative and fine. Also block a short on a name that was down 10% **yesterday** (restriction carries over) [I; the carry-over is [S] but whether the repo handles it I did not check].
- **Locate and borrow:** Rule 203 requires a documented locate before any short sale, and threshold-list securities have persistent fails. [S] regsho.htm. Whether the Moomoo paper account enforces a locate or hard-to-borrow list: **not found** in my search. Margin for shorts in the paper account (60% initial, 50% maintenance) is from CONTEXT.md. Short borrow cost is not modelled in what I found.
- **Practical rules [I]:** (a) keep the short side to liquid names (market cap at least $1B, ADV at least 1M) where borrow is rarely a problem; (b) never short a stock with a squeeze signature (pre-market move above +10% with no catalyst, or recent 3x relative volume on the up side); (c) the first live short should be a small test on an earnings-down large cap, specifically to learn whether the paper account rejects or partly fills shorts; (d) shorts have an uncapped loss tail and the watchdog polls every 5 minutes with no resting stops, so use the smaller of the two size caps for shorts.

---

## 3. Types to avoid, and why each one breaks the strategy

All reasons are [I] unless a source is given. The hard rules in the competition (market cap at least $500M, price at least $1) already remove many of these.

| Type | Why it breaks an opening-range breakout | Rule |
|---|---|---|
| ADRs, especially unsponsored or thin-US-volume ones | The home market has already done most of the price discovery overnight, so the US opening bar carries less new information; US volume is a minority of total volume, so relative volume and the 1M-share floor can be misleading; the earnings of Chinese and other ADRs print at odd hours and gap hard. Sponsored mega-caps (BABA, PDD, NTES) have large US volume | allow ADRs only with ADV at least 1M shares and at least $30M US dollar volume; exclude unsponsored ones |
| Recent IPOs (first ~30 sessions), SPACs | The 14-day volume, ATR and opening-bar baselines do not exist or are polluted by the IPO window; Nasdaq analysis says the IPO pop is mostly in the opening auction [S2] https://www.nasdaq.com/articles/what-happens-to-ipos-over-the-long-run-2021-04-15 ; SPACs sit near $10 trust value with tiny ATR | require at least 60 sessions of history; exclude SPACs and blank-check vehicles. Note Bending Spoons (BSP, reports 20 Nov) is listed on Nasdaq as a $29B foreign issuer with unknown history, so it is a candidate for this rule |
| Biotech binary events | A gap past any stop, no fill at the stop price, and the move is complete at the open. Also LULD pauses | exclude names with an FDA or trial catalyst flag when a news count shows one |
| Halted, or at or near LULD limit states | Tier 1 stocks above $3 have 5% bands, Tier 2 above $3 have 10%; if price does not leave the limit state in 15 seconds a five-minute trading pause follows. [S] https://www.luldplan.com (opened). Stops and entries cannot execute in a pause, and the 15-minute polling cycle can see stale data | skip a name whose last price is within 1% of a band edge or whose snapshot shows halted. Whether bands double in the opening 15 minutes is **unresolved**: the plan site says only the last 25 minutes double, while NYSE and some explainers still say the first 15 minutes also do |
| Leveraged and inverse single-stock or sector ETFs | Decay and path dependence; spreads and premium/discount at the open; moves are driven by the underlying, whose own relative volume is the right signal. Exception: the TQQQ/QQQ ORB papers (section 4) are the only published ORB evidence on a leveraged product | exclude all except QQQ and possibly TQQQ, treated as a separate index leg (section 4) |
| Merger-arbitrage targets pinned at a deal price | They gap once on the announcement and then trade in a tight range near the offer, with volatility falling as deal odds rise [S2] NY Fed report above. Relative volume can be high on day 1 and the breakout has nowhere to go; the tail is a broken deal, a gap down through any stop | exclude names with a pending cash deal flag in news; practical test: ATR below 0.5% of price while relative volume above 3 |
| Stocks under $10 | Paper and Aziz use a $5 floor, and with the $0.50 ATR floor a $5 to $10 stock must move 5% to 10% a day, which selects speculative names where the $0.99 per order fee and spread are a bigger share of a tight stop | my $10 floor is [I]; the $5 floor is [S] |
| Closed-end funds | Priced off NAV, trade in narrow bands around it, tiny ATR in percent, ADV often below the 1M floor | exclude by name/type |
| Near-limit, thin ADRs on earnings | See ADR row; Whispers and Nasdaq lists in section 6 include several ADRs (VNET, TUYA, FUTU, YMM, DAO, RERE, KC, BZ, GDS, GOTU, HDL, CHA, QFIN, TIGR) whose US ADV I did not check | run through the snapshot ADV and dollar floor |

---

## 4. ETFs: do sector or leveraged index ETFs carry the ORB edge better than stocks?

**The authors' separate paper:** Zarattini and Aziz, "Can Day Trading Really Be Profitable? Evidence of Sustainable Long-term Profits from Opening Range Breakout (ORB) Day Trading Strategies vs. Benchmark in the US Stock Market", SSRN 4416622, April 2023 (SSRN abstract page 403, so I read the PDF copy on wealth-lab.com). [S] https://wealth-lab.com/api/discussion/download/pdf/6590-ORB-Strategy-pdf (text extracted).
- Setup: 5-minute ORB on QQQ, 1 Jan 2016 to 17 Feb 2023; enter at the open of the second 5-minute candle, stop at the first candle's low (long) or high (short); target 10R or end of day; risk 1% per trade; leverage cap 4x; $25,000 start; commission $0.0005 per share; **no slippage assumed**.
- QQQ: $25,000 grew to $192,806, total return 675% versus 169% for buy and hold (the paper calls 169% "annualized", which is a slip, it is total); alpha 33% a year net of commission (p = 0.0025), beta not distinguishable from zero; 1,795 trades, 51% long and 49% short; Sharpe 1.12, annual return 31%; win rate 24%, average PnL 0.13R. The leverage cap forced under-sizing on about 60% of trades; without a cap the growth was 1,630%.
- TQQQ (3x): total return 1,485%, alpha 47%, Sharpe 1.18, annual return 46%, average 0.18R, only 10% of days hit the leverage cap.
- Tuned variant: stop at 5% of the 14-day ATR, no target, TQQQ: 9,350% gain and alpha 93%. The paper admits this assumes no slippage and that a $0.08 stop on a $25 stock "will likely be exceeded" with size. The paper's own text says $25,000 would become $6,400,000, which is inconsistent with a 9,350% gain (that is about $2.4M); treat the tuned variant as unreliable.
- Secondhand cross-check: CXO's summary reports 33.2% versus 14.9% CAGR, 1,795 trades, zero slippage, commission $0.0005 [S] https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy (opened; the TQQQ results are paywalled there). The retail repository blog adds the 1,484% figure and a note that the model has no slippage [S] https://retailtradersrepository.substack.com/p/trading-research-paper-can-day-trading-really-be-profitable .

**Decay: unconfirmed, with two warning signs.**
- An independent replication on five index CFDs (NQ, SPX, Dow, DAX, FTSE), January 2015 to June 2026, with cash-session minute data: gross NQ result reproduces (+0.131R, 23.2% hit rate against the paper's +0.13R and 24%); after a spread and slippage charge of 6% to 12% of risk per trade the net is about zero for NQ (+0.002R) and negative for the other four; the out-of-sample years 2021 to 2026 are at best +0.06R on NQ; 2015-2017 were negative everywhere. [S] https://www.mql5.com/en/blogs/post/776235 (opened; hobbyist, CFD data, not QQQ or TQQQ). Rule minus random-direction benchmark: NQ +0.124R net (t 2.1), roughly the size of the round-trip cost.
- A search summary mentions one personal-project write-up claiming the edge "collapsed post-2021" [S2, unverified]. Concretum's Alpaca/TQQQ post states the region after 17 Feb 2023 is out of sample but publishes no numbers in the text I could read (they are in a Colab notebook) [S] https://concretumgroup.com/orb-strategy-backtest-in-python-using-alpaca-10-years-of-free-data/ . **Decay on QQQ/TQQQ itself: not established; the net-of-spread evidence is negative to zero on index CFDs.**

**Does the ETF carry the edge better than single stocks? No evidence that it does, and the data point the other way for this system:**
- The stocks-in-play paper's whole point is that the edge sits where relative volume is abnormal. QQQ is rarely "in play" by that definition, and the base all-stocks ORB without the volume filter earned only Sharpe 0.48 [S]. The QQQ paper's Sharpe of 1.12 to 1.18 is below the stocks-in-play 2.81 (different periods, different stops, both gross of slippage).
- QQQ is in the stocks-in-play paper's best 15-minute list (+134R cumulative, in-sample, ticker-level) [S] Table 4 of the main PDF; that is a datapoint for the 15-minute range, not a proof.
- Implementation mismatch [I]: the QQQ papers enter at 09:35 and use a stop of the first 5-minute bar (QQQ) or 5% of ATR (TQQQ), about a few cents. The live system cycles every 15 minutes with a 0.5 x ATR stop and enters from 09:47. The tight-stop result cannot be run on this polling.
- Cost mapping [I]: at $38k notional in QQQ the commission is about $2 round trip (about 0.5 bp), so cost is not the constraint; spread and slippage on a tight stop is.
- Sector ETFs (XLK, SMH, XLE and the like): I found **no** ORB evidence on them. Not found.
- Leveraged ETFs (TQQQ, SOXL): the 3x product delivers the QQQ signal at three times the dollar move, which is the authors' device to get around the 4x broker leverage cap. In this competition the cap is 40% of initial assets per ticker and 1.4x gross, so TQQQ would let one position carry about 3x the index exposure per dollar. That raises variance and the risk-design judging criterion would punish it [I]. SOXL (semiconductors 3x) is a concentration of exactly the correlated exposure the day 2 list already over-represented.
- Verdict [I]: do not swap the single-stock leg for ETFs. A QQQ-only ORB is at most a design-score leg like the SPY noise-area leg, with the expected edge in the order of the 0.1R per trade the paper reports gross, minus costs that eliminate most of it in the independent CFD test.

---

## 5. A scriptable pre-market scoring rule

### 5.1 What is wrong with the current rule (from `skills/scout/scripts/rank_candidates.py`)

Current: `score = |pre_price/prev_close - 1| * pre_price * pre_market_volume / market_cap`, over the 400 highest 5-day average turnover names, minimum $1M pre-market dollar volume, top 20.

1. It normalises pre-market dollar volume by market cap. That measures size-relative activity, not unusualness. A name that always has heavy pre-market trading relative to its cap (large-cap semis and mega-cap tech with retail interest) scores high every morning. The paper's measure is activity relative to the stock's own normal volume. A snapshot-only version is pre-market volume divided by the 14-day average daily volume.
2. It multiplies by the gap, so a 4% gap on thin volume and a 2% gap on huge volume trade off arbitrarily. No source I found supports a multiplicative form. Aziz and SMB use the gap as a gate (2% and 3%), then volume.
3. No sector term. A sector-wide move produces many correlated names and tells you less about stock-specific news [I; Savor's result is about information, not sectors].
4. A top-400 turnover universe is dominated by mega-caps and can miss mid-cap reporters entirely (BBWI $3.7B, KSS $2.6B, URBN $7.1B, DKS $12.5B, ESTC $8.5B) which are classic in-play names on their reporting day. Forced inclusion matters.
5. No catalyst term, although the paper says the catalyst is what makes volume matter, and the existing news step is not used in the ranking.

### 5.2 Proposed rule (v2)

Universe (screen once at 08:55 ET):
- US-listed common stocks and ETFs excluded except QQQ/SPY; price (pre-market, else last) at least $10; market cap at least $1B (competition floor is $500M; the extra margin is [I], from Berkman and CXO on reversal concentrating in smaller, harder-to-arbitrage names); 14-day ADV at least 1,000,000 shares **and** at least $30M ADV in dollars (the paper's 1M-share floor plus a dollar floor to cut the low-price speculative end; [I]).
- Keep the existing top-400-by-average-turnover screen as the base (it is the proven call), then **add** the forced names below, so the scored set is about 400 plus up to 40.
- Exclude: unsponsored ADRs, SPACs, closed-end funds, leveraged and inverse ETFs, recent IPOs (fewer than 60 sessions), pending-cash-deal targets, and names with a binary FDA or trial catalyst in the news items.

Per name (all fields from the snapshot):
- `gap = pre_price / prev_close - 1`
- `pm_adv = pre_market_volume / avg_volume_14d` (pre-market volume as a fraction of a normal full day)
- `idio_gap = gap - median(gap of same-sector names in the universe)` when the sector has at least 5 names, else `gap - gap_SPY`
- `catalyst = 1.0 if earnings_flag (bmo_today or amc_yesterday); 0.5 if news_count >= 2 (published since the last close); else 0`

Gates (all must pass to be ranked by score; forced names skip the gap and volume gates):
- `2% <= |gap| <= 15%` (2% is Aziz's scan; 15% is already `max_gap_pct` in the repo)
- `|idio_gap| >= 1%` (the move is not just the sector or the market)
- `pre_market_dollar_volume >= $1M` (existing) and `pm_adv >= 0.003` (0.3% of a normal day; a floor [G], to be calibrated from the shadow log)

Score (percentile ranks inside the gated set):
`score = 0.6 * pct_rank(pm_adv) + 0.4 * catalyst`

Selection:
- Take the top 20 by score with a **cap of 3 names per sector** (stops one sector filling the list, which is what day 2 looked like).
- **Add**, regardless of rank, up to 10 forced earnings names (rule 5.3), largest market cap first, flagged `forced`.
- Final watchlist up to 30 names. Names with `earnings_flag` null and `news_count == 0` get `no_catalyst = true`.

Strategy-side changes the scout output feeds:
- For `no_catalyst` names require opening-bar relative volume at least **2.0** instead of 1.0. Evidence: SMB's "above 2 is in play" [S], Savor and Berkman on no-news attention gaps reversing [S2]. The 2.0 is [I].
- Keep the existing 09:46 relative-volume ranking and top-6 selection unchanged. It is the sourced step.

Evidence behind each term, with its label:
| Term | Evidence | Label |
|---|---|---|
| pm_adv rank | Opening relative volume is the sourced predictor; pre-market volume over normal is the available pre-open proxy; no source shows pre-market predicts opening RVOL | [I] built on [S] |
| gap gate 2% to 15% | Aziz scan uses 2%; SMB super stock in play 3%; 15% matches the repo; very large gaps are where reversal and pinned deals concentrate | practitioner and [I] |
| idio_gap | Savor: info-driven versus no-info shocks; no ORB-by-sector evidence | [I] |
| catalyst 0.4 weight | Paper's catalyst list, SMB catalyst requirement | [S] qualitative, weight is [G] |
| $10, $1B, $30M floors | Paper $5 and 1M shares; Berkman and CXO on small names; my tighter floors | [I] |
| sector cap 3 | Correlation and day-2 observation | [I] |
| forced earnings | Earnings lead the paper's catalyst list; mid-caps fall outside the top-400 turnover screen | [S] qualitative |

Expected effect: **cannot be stated in numbers.** The only quantified link is relative volume versus R at the open (-0.02R below 1, +0.08R above 1, with the 5-minute definition). The goal of the new score is to raise the share of watchlist names that clear the opening relative volume of 1 (5 of 20 on day 2); I have no estimate of the new share. Build and test in under a day: yes, the prototype `rank_v2.py` is stdlib only and ran on synthetic data (16 picked and 4 forced from 56 symbols, 3-per-sector cap respected; smoke test only). It needs three inputs the old snapshot did not save: `avg_volume_14d`, `sector`, and `news_count`. Whether `quote_market_snapshot` returns average volume and sector, I did not check (no Moomoo calls allowed); `quote_stock_screen` factor names would need a live check. Main failure: pre-market volume and move may carry little information about opening relative volume for liquid names, in which case the score reduces to the earnings list. Mitigation: shadow-log, for every scored name, the v1 score, the v2 score, and the realised 09:46 relative volume, then compare ranks after two sessions.

### 5.3 Forced earnings rule

Add to the watchlist, regardless of score, every name in the static calendar (section 6) that is: reporting **before the open today**, or **after the close yesterday**; market cap at least $1B (use $500M to be minimal, but see ADR caveat); and passes the ADV floor from the snapshot; up to 10 names, ranked by market cap. Apply the avoid-list in section 3 (ADR thinness, recent IPOs). Ship the calendar as a static JSON file in `config/` (I produced one from Nasdaq's feed, path at the top), not a live call, because the scout's cloud environment may not reach Nasdaq's feed. Refresh by hand each evening from https://api.nasdaq.com/api/calendar/earnings?date=YYYY-MM-DD or the Nasdaq page. Nasdaq's Time field is a projection; for before-open names, confirm that the 09:46 relative volume is above 1 before trading (already enforced).

---

## 6. Likely stocks in play, remaining sessions

Method: for session D, "in play" candidates are before-open reporters on D plus after-close reporters on the previous trading day. Source for all rows: Nasdaq earnings calendar feed, pulled 19 Nov 2026 by curl, filtered to market cap at least $0.5B. [S] https://api.nasdaq.com/api/calendar/earnings?date=2026-11-19 (and the other dates). Times are Nasdaq projections. Cross-checked with Earnings Whispers weekly pages [S] https://www.earningswhispers.com/calweek/20261116 and https://www.earningswhispers.com/calweek/20261123 (opened). Whispers lists a subset: it omits ZM, NTES, YMM, SJM, VVV and many others that Nasdaq has, and it adds small names (NTIC, SPWR, GRRR, CLIR). I did not open Nasdaq's HTML page (timed out); the feed is the same data. Market caps are Nasdaq's. ADV and ADR thinness not checked (no snapshot access).

Company-confirmed dates (through search summaries or a syndicated copy of the company notice unless noted): Deere call Wed 25 Nov 9:00 a.m. CT [S] https://finviz.com/news/421094/deere-to-announce-fourth-quarter-2026-financial-results ; Ross Stores results Thu 19 Nov about 4:00 p.m. ET [S2] https://finviz.com/news/417559/ross-stores-inc-announces-third-quarter-2026-earnings-release-and-conference-call ; Analog Devices release Tue 24 Nov 7:00 a.m. ET [S2] https://www.analog.com/en/newsroom/press-releases/2026/10-22-2026-adi-report-4q-fy2026-financial-results.html (title and snippet seen, page timed out); and, via a single syndicated article [S] https://news.ifyouspent.com/en/news/thanksgiving-week-earnings-dell-workday-zoom-hp-deere-november-2026 : Zoom Mon 23 Nov after close, Medtronic Tue 24 Nov before the open, Workday Tue 24 Nov after close (an Earnings Whispers page shows 26 Nov, an estimate that conflicts with the company notice per that article), Dell Tue 24 Nov after close (Dell's own IR page was read via that article, my own Dell search found no FY27 Q3 notice), HP Inc Tue 24 Nov after close. **Not confirmed from any company source:** Intuit (a third-party projection says 19 Nov after close), Autodesk, HPE, Walmart, Alibaba, PDD, and the rest. Re-check the day before.

### Thu 19 Nov (today)
- In play from after-close yesterday (18 Nov): PANW ($253B), P/Everpure ($33.9B), WWD ($18.3B), UGI ($8.0B), SNEX ($6.6B), NJR ($5.6B), CPA ($5.5B), JOYY ($3.9B), HP ($3.6B), KLIC ($3.4B), SBLK ($3.0B), UTI ($1.2B).
- Before the open today: WMT ($1,012B), BABA ($210B, ADR), PDD ($110B, ADR), NTES ($76B, ADR), WSM ($29.5B), WMG ($17B), FUTU ($12.2B, ADR), YMM ($8.7B, ADR), ROAD ($4.5B), VVV ($4.2B), MANU ($3.7B), BBWI ($3.7B), MMS ($3.4B), DAO ($2.3B, ADR), LQDT ($1.4B), TEN ($1.4B).
- After the close today (they matter tomorrow): INTU ($85.7B), ROST ($70.4B), KEYS ($48.4B), ESTC ($8.5B), ESE ($7.1B), GAP ($6.8B), POST ($3.5B), BULL ($2.6B), GLOB ($1.8B).
- Plausibly the largest earnings-driven names today: WMT, BABA, PDD, PANW, WSM, BBWI.

### Fri 20 Nov (monthly option expiry)
- In play from after-close 19 Nov: INTU, ROST, KEYS, ESTC, ESE, GAP, POST, BULL, GLOB (list above); also timing-unspecified HUBG ($1.5B), FORTY ($1.9B).
- Before the open: BSP/Bending Spoons ($29.4B; recent foreign issuer, see section 3), BJ ($14.1B), MOG.A ($10.4B), FRO ($10.1B), IESC ($6.9B), BKE ($2.2B), RLX ($1.8B, ADR), WRD ($1.3B, ADR).
- Best candidates: INTU, ROST, KEYS, GAP, ESTC; plus BJ in the morning.

### Mon 23 Nov
- After-close Fri 20 Nov: none listed by Nasdaq or Whispers.
- Before the open: only VNET ($0.7B, ADR) listed (Whispers adds BLRX). **Essentially no earnings catalyst.** Any watchlist for 23 Nov will be news, sector or macro driven (an unconfirmed flash PMI per the earlier worker), so expect fewer names with relative volume above 1 [I].
- After the close (for 24 Nov): HPE ($61.2B), A ($48.6B), ZM ($26.7B), SYM ($20.0B), J ($18.5B), SMTC ($10.0B), AMTM ($5.2B), CENT/CENTA ($2.9B), DAC ($2.7B), TUYA ($1.0B), CMP ($0.9B), FLNC ($0.8B).

### Tue 24 Nov
- In play from after-close 23 Nov: HPE, A, ZM, SYM, J, SMTC, AMTM, CENT, DAC (above). Check ZM and HPE company dates (ZM company notice via secondhand; HPE not found).
- Before the open: ADI ($185.9B), MDT ($130.9B), DLTR ($26.2B), BBY ($20.6B), BURL ($14.8B), SJM ($14.3B), DKS ($12.5B), DY ($6.7B), VIPS ($6.2B), ANF ($6.1B), MMED ($5.0B), CMBT ($5.0B), BILI ($5.0B), BWLP ($3.5B), KSS ($2.6B), KC ($1.9B).
- Heavy retail cluster (BBY, DLTR, BURL, DKS, ANF, KSS), the type that appears in the worst-performers table of the main paper (anecdote, in-sample) [S].
- After the close (for 25 Nov): DELL ($205.2B), ADSK ($53.3B), WDAY ($44.1B), HPQ ($25.9B), NTNX ($15.4B), URBN ($7.1B), AMBA ($2.4B), BBAR ($2.0B, ADR), QFIN ($0.6B, ADR).

### Wed 25 Nov (pre-Thanksgiving; the richest day for in-play names)
- In play from after-close 24 Nov: DELL, ADSK, WDAY, HPQ, NTNX, URBN, AMBA, BBAR, QFIN.
- Before the open: DE ($175.0B), LI ($11.3B, ADR), BZ ($6.2B, ADR), GDS ($3.3B, ADR), HDL ($0.7B), GOTU ($0.6B).
- Macro the same morning (earlier worker's note, [S2]): GDP second estimate, PCE and durable goods at 08:30.

### Thu 26 Nov
- Market closed.

### Fri 27 Nov (closes 13:00 ET)
- After-close 25 Nov: only FINV ($0.6B). Before the open: none (CHA $2.6B, NAT $1.4B with no time). **No earnings catalyst.** [S] Nasdaq feed.
- Practical points [I]: the market closes at 13:00 ET, so the system's "flat by 15:50" and entry cycles to 13:45 do not match the clock; entries must stop well before 13:00, and positions must be flat before the 13:00 close (confirm how Moomoo treats early-close days). This is outside my slice but worth one check.

Summary for planning: strongest earnings sessions are Thu 19 (today), Fri 20, Tue 24 and Wed 25. Mon 23 and Fri 27 are empty, so the scout there depends on news counts and unusual pre-market volume, and the no-catalyst relative-volume threshold of 2 matters most.

---

## 7. Ranked recommendations

Each: what to change, exact rule, evidence, expected effect, buildable in under a day, main failure.

1. **Replace the scout score and add the sector cap (section 5.2).**
   Change: `skills/scout/scripts/rank_candidates.py`. Rule: gate `2% <= |gap| <= 15%`, `|idio_gap| >= 1%`, `pm_adv >= 0.003`, `$1M` pre-market dollars; `score = 0.6 * pct_rank(pre_market_volume / avg_volume_14d) + 0.4 * catalyst`; at most 3 names per sector; price at least $10, market cap at least $1B, ADV at least 1M shares and $30M.
   Evidence: relative volume is the sourced predictor [S]; the rest [I] and practitioner. Effect: unquantified; target is more than 5 of 20 clearing opening RVOL 1. Buildable: yes (prototype provided). Failure: pre-market volume may not predict opening volume; mitigate with a shadow log of old score, new score and realised 09:46 relative volume.
2. **Forced earnings inclusion from a static calendar (section 5.3).**
   Rule: before-open today plus after-close yesterday, market cap at least $1B, up to 10, flagged forced. Evidence: earnings lead the paper's catalyst list [S]; the top-400 screen misses mid-caps [I]; calendar from Nasdaq feed (section 6). Effect: unquantified; ensures Tue 24 and Wed 25 retail and tech reporters are measured at 09:46. Buildable: yes. Failure: projected times and ADR thinness; Nasdaq projections can be wrong.
3. **Require opening relative volume at least 2.0 for no-catalyst names.**
   Change: `min_relative_volume` per name. Evidence: SMB (above 2 is in play) [S]; Savor and Berkman on no-news gaps reversing [S2]. Effect: unquantified. Buildable: yes (one field). Failure: cuts trade count on empty days (Mon 23, Fri 27).
4. **Measure opening relative volume on a wider set at 09:46.**
   Since the only sourced filter is observed after the open, the scout list is a candidate generator; if the snapshot call allows, check up to 50 names, not 20, at the 15-minute mark. Evidence: the paper selects the top 20 by relative volume out of the whole universe [S]. Effect: unquantified. Buildable: depends on snapshot batch limits (not checked). Failure: longer cycle time (cycles already take several minutes).
5. **Shorting: keep it on, make the first one a small test on an earnings-down large cap.**
   Rule: shorts only for market cap at least $1B, not down 10% today or yesterday (Rule 201), no squeeze signature, half the long risk size. Evidence: SEC release [S]; Engelberg et al. [S2]. Failure: unknown paper-account borrow handling (not found).
6. **Do not move to sector or leveraged ETFs.** QQQ at most as a design leg. Evidence: section 4; independent CFD replication nets to about zero [S]. Failure of ignoring this: adds variance and a judging penalty for no sourced edge.
7. **Avoid list (section 3) as hard filters:** unsponsored or thin ADRs, recent IPOs under 60 sessions, SPACs, closed-end funds, leveraged and inverse ETFs, pending-cash-deal targets, binary biotech catalysts, names within 1% of a LULD band. Evidence: mostly [I]; LULD [S]. Failure: over-filtering on a tiny sample.

---

## 8. Not found, unresolved, or not checked

- No source shows pre-market move or pre-market volume predicting opening relative volume or ORB profit.
- No ORB split by long/short, market cap, price, sector or earnings day.
- No study of first-session-after-earnings intraday continuation by surprise sign; no gap-size continuation table.
- Index inclusion: not researched.
- Moomoo paper-account locate and borrow behaviour: not found.
- LULD opening-window doubling: sources conflict; plan site says last 25 minutes only.
- Several papers are secondhand (Savor, Gao et al., Womack, Engelberg et al., Martineau, Akbas et al., Heston at S level only for the arXiv text).
- The Berkman PDF at the University of Kansas and the Cambridge full text were not readable; magnitudes are from CXO.
- Dell, Autodesk, HPE, Intuit, Walmart and most others: no company-source date seen.
- Day 1 and day 2 watchlists and realised relative volumes: not available locally.
