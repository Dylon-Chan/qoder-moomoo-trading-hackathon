ISSUES

# 13. Would this agent do better buying options? (round 2, both sides)

Research only. No Moomoo tool called, no order placed, no repo file edited. Simulated competition account, not investment advice.

ISSUES because: (a) all option quotes are from the public Cboe feed, which is 15 minutes delayed and was taken mid-afternoon, not at the 09:47 to 10:45 ET entry window; (b) whether the Moomoo MCP serves real-time option quotes, and the fill price the paper engine uses, are undocumented; (c) the per-trade edge for THIS strategy (15-minute ORB, 0.5 x ATR stop, top 6) is not published, so the edge side is inferred from the paper's 5-minute, 10%-of-ATR variant; (d) the leaderboard is not public, so "top 3" is a parameter, not a number.

Labels: [S] sourced (I opened the page or file and the number is there), [2nd] secondhand (search summary or another page quoting it), [I] inferred (my arithmetic or reasoning), [G] guess, [ND] not documented / not found.

---

## 0. The straight answer

1. Replacing shares with options in the opening-range-breakout (ORB) leg does NOT raise expected return. At equal delta exposure the option's expected value is the share's expected value minus a cost gap of roughly 14 to 100 bps of underlying per trade (against about 2.5 bps for shares), plus or minus convexity. Convexity only pays if the stock moves more than the option priced in, which on a stop-based, polled strategy with a 40 to 45 percent hit rate is not something the evidence supports. [I, from section 2 table and the Monte Carlo in section 3]
2. Options raise expected return only when all three hold: (i) the gross edge per trade is larger than the option break-even (AAPL about 16 to 18 bps, NVDA 21 to 36, TSLA 24 to 35, PLTR 46 to 60, AMD 47 to 100, mid-cap earnings names 45 to 190), (ii) the option is liquid enough that the spread is 1 to 3 percent of mid and prints are fresh, (iii) you size the option to the same delta as the shares. The paper's per-trade edge converted to these names is 2 to 10 bps (AAPL), 6 to 29 (NVDA), 8 to 37 (AMD) for the 5-minute, 10% ATR-stop variant, and I infer about 40 percent of that for the live 15-minute variant. So condition (i) fails almost everywhere and holds at best for NVDA/AMD/TSLA-type names on the very highest relative-volume days. [I]
3. Options raise variance, cleanly and a lot, when sized by delta-exposure above the 38 percent share cap. Expected value then scales with the edge sign: positive edge gives 3 to 4 times the share EV; zero edge gives a loss of about $85 to $190 per trade at 1x equity delta exposure (0.09 to 0.19 percent of equity per trade). [I, simulation, section 3]
4. For a top-3 return-leaderboard target over six sessions the option route increases the probability of a very large result and increases the probability of a large loss about equally. In my sensitivity runs (NVDA, 12 trades, 1x-equity delta exposure) P(total return at least +10 percent) is 0.11 to 0.18 at zero edge and 0.22 to 0.30 at an edge of about +37 bps gross per trade, against 0.00 for shares; P(total at most -5 percent) is 0.38 to 0.40 at zero edge and 0.22 to 0.25 at the +37 bps edge, against 0.01 to 0.04 for shares. These are sensitivities, not findings (inputs: drift, realized-to-implied vol ratio, i.i.d. trades). [I]
5. The cheaper way to buy variance is shares, not options: shares cost about 2.5 bps per trade, options 14 to 100 bps for the same delta. Raise the per-trade risk and use the per-ticker cap (38 to 40 percent) and the 1.4x gross cap first; use options only for the part of the exposure you cannot get in shares, accepting that every extra dollar of delta bought through options carries 6 to 40 times the cost. [I]
6. The judging rubric penalises high risk even when profitable (handbook text quoted in CONTEXT.md). The option sleeve is only defensible as a small, capped, logged satellite (design in section 9), and the honest label for it is "variance purchase with negative expected value".

---

## 1. Real quotes (Part A, item 1)

Source: Cboe delayed quotes JSON, https://cdn-api.cboe.com/api/global/delayed_quotes/options/<TICKER>.json, no login. [S]

Timestamps: file pulled 2026-11-18 19:03 to 19:09 UTC (14:03 to 14:09 ET); the feed's `last_trade_time` for stocks reads 13:42 to 13:53 ET, so quotes are 15 minutes delayed. A second pull at 19:15 to 19:16 UTC gave identical straddle mids within 1 percent (NVDA 7.33 to 7.33, AAPL 6.73 to 6.72), so the table below is stable. Underlying: NVDA 152.08 (-2.2 percent on the day), TSLA 386.57, AMD 520.97, AAPL 353.85, META 616.55, PLTR 157.83, TGT 171.30 (+7.4), LOW 222.47, TJX 144.01 (+10.9), WMT 127.32, INTU 313.69. Raw files and scripts: /private/tmp/claude-502/-Users-cdg0001108-Documents-ws/98a78d0e-5733-493e-aa6c-1278435ede21/scratchpad/opt/ (snap1/*.json is the table below; chain.py, table.py, pos2.py, sim2.py, gap.py).

Caveat that biases the table in the option's favour: it is 13:48 ET on a quiet afternoon. Entries happen 09:47 to 10:45 ET on the event morning, when option spreads are widest (Almeida et al. find relative spreads lowest 10:00 to 14:00 and widest at open and close, in report 02 [2nd]). Treat every spread below as a lower bound.

Event dates (searched this session): NVDA reported Q3 FY27 on 17 Nov 2026 after the close (8-K excerpt in search results: https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000088/q3fy27pr.htm, and the conference call notice) [2nd]. TJX reported Q3 FY27 on 18 Nov 2026 (8-K: https://www.sec.gov/Archives/edgar/data/0000109198/000010919826000058/tjxq3fy27earningspressrele.htm) [2nd]. TGT: 18 Nov pre-market per report 08 (investor-page citation); my own search returned only the 2025 report, so I could not re-confirm [ND]. LOW: date inferred from the gap and iv30 drop, not confirmed [ND]. WMT and INTU: IV of about 100 percent and 155 percent on the 20 Nov weekly says an event is inside that expiry; I did not confirm dates, so I label them "pre-event, unconfirmed" and not "reported".

Calls. Columns: delta, strike, bid/ask, mid, spread as percent of mid, IV, open interest (OI), volume today, minutes since the contract's last print (the feed's last_trade_time against the stock's last tick). 261120 = Fri 20 Nov weekly (2 trading days to go at the quote time), 261127 = Fri 27 Nov weekly.

NVDA (reported 17 Nov AMC; iv30 52, -20 percent on the day)
- 261120 C152.5 d.50 3.45/3.55 mid 3.50 2.9% IV 79 OI 2,939 vol 21,427 last print 0 min
- 261120 C148 d.68 6.10/6.15 mid 6.12 0.8% IV 81 OI 552 vol 607 last print 1 min
- 261120 C143 d.84 9.95/10.05 mid 10.00 1.0% IV 85 OI 275 vol 639 last print 3 min
- 261127 C152.5 d.51 5.35/5.45 1.9% IV 58 OI 483 vol 2,087 last print 1 min
- 261127 C146 d.69 9.25/9.40 1.6% IV 60 OI 58 vol 67 last print 18 min
- 261127 C140 d.82 13.65/14.10 3.2% IV 63 OI 455 vol 219 last print 1 min

TSLA
- 261120 C387.5 d.49 6.85/7.00 2.2% IV 62 OI 827 vol 3,442 print 0 min
- 261120 C377.5 d.69 13.00/13.15 1.1% IV 66 OI 1,861 vol 1,430 print 2 min
- 261120 C365 d.86 22.70/23.55 3.7% IV 71 OI 3,227 vol 119 print 13 min
- 261127 C387.5 d.51 11.40/11.70 2.6% IV 49 OI 384 vol 463 print 0 min
- 261127 C372.5 d.69 20.25/21.40 5.5% IV 52 OI 188 vol 9 print 169 min
- 261127 C355 d.85 33.80/35.50 4.9% IV 55 OI 249 vol 10 print 17 min

AMD
- 261120 C522.5 d.51 16.30/16.75 2.7% IV 109 OI 506 vol 796 print 0 min
- 261120 C500 d.70 30.00/30.65 2.1% IV 114 OI 5,190 vol 1,599 print 1 min
- 261120 C475 d.85 47.75/51.50 7.6% IV 115 OI 478 vol 98 print 37 min
- 261127 C490 d.70 44.65/46.40 3.8% IV 84 OI 406 vol 54 print 4 min
- 261127 C455 d.85 70.90/75.55 6.4% IV 92 OI 72 vol 1 print 237 min

AAPL
- 261120 C355 d.46 2.67/2.79 4.4% IV 30 OI 16,533 vol 10,452 print 0 min
- 261120 C350 d.68 5.75/5.90 mid 5.83 2.6% IV 32 OI 20,860 vol 1,812 print 3 min
- 261120 C345 d.84 9.70/10.05 3.5% IV 36 OI 9,985 vol 544 print 3 min
- 261127 C355 d.49 4.80/4.95 3.1% IV 24 OI 2,682 vol 2,331 print 0 min
- 261127 C347.5 d.69 9.55/9.85 3.1% IV 26 OI 120 vol 11 print 8 min
- 261127 C337.5 d.86 16.95/19.40 13.5% IV 31 OI 39 vol 10 print 249 min

META
- 261120 C617.5 d.50 10.10/10.30 2.0% IV 56 OI 318 vol 807 print 5 min
- 261120 C602.5 d.71 19.30/19.60 1.5% IV 59 OI 38 vol 52 print 100 min
- 261120 C587.5 d.85 31.10/31.70 1.9% OI 0 vol 0 (no print today)
- 261127 C597.5 d.69 28.00/28.95 3.3% OI 20 vol 5 print 240 min
- 261127 C575 d.84 44.50/48.65 8.9% OI 51 vol 1 print 191 min

PLTR (Friday weeklies only)
- 261120 C157.5 d.53 4.05/4.25 4.8% IV 83 OI 1,280 vol 2,552 print 0 min
- 261120 C152.5 d.71 7.10/7.50 5.5% IV 87 OI 955 vol 1,671 print 0 min
- 261120 C148 d.83 10.60/11.20 5.5% IV 93 OI 31 vol 139 print 8 min
- 261127 C150 d.71 10.70/11.10 3.7% OI 254 vol 62 print 23 min

Names that reported this week (mid-caps, the case round 1 dropped)
- TGT (+7.4%, iv30 -28%): 261120 C167.5 d.73 4.90/5.30 7.8% OI 389 vol 1,026; C165 d.84 6.60/7.35 10.8%; ATM C172.5 11.2%; 261127 ATM 11.9%.
- LOW: 261120 C222.5 d.51 3.00/3.60 18.2%; C217.5 d.73 6.00/6.90 14.0%; C212.5 d.87 9.50/11.20 16.4% (last print 256 min); 261127 11.9% to 17.0%.
- TJX (+10.9%, iv30 -23%): 261120 C144 d.51 1.85/2.35 23.8%; C141 d.73 3.70/4.10 10.3% vol 3,179; C139 d.83 4.70/5.80 21.0%; 261127 13.6% to 26.2%.
Pre-event, unconfirmed: WMT 261120 5.4% to 8.2% (IV 102 to 113); INTU 261120 14.5% to 17.4% with OI of 3 to 11 at the 0.5 and 0.7 delta strikes.

Puts at about 0.70 delta mirror the calls with slightly wider spreads (NVDA P157.5 0.7%, AAPL P357.5 2.9%, TSLA 261127 P402.5 20% with volume 0, TJX 261120 24%).

Reading:
- The liquid single names are AAPL, NVDA, TSLA, AMD at the nearest weekly: spread 0.8 to 4 percent of mid, prints within 0 to 3 minutes at 0.50 to 0.70 delta. META is tight but thin (OI 38, last print 100 minutes at 0.70 delta). PLTR is 4 to 6 percent.
- Spreads widen with delta and distance: deep ITM and next-week strikes are where the prints stop. AAPL 261127 d.86: 13.5 percent, last print 249 minutes ago. AMD 261127 d.85: volume 1, 237 minutes. META 261120 d.85: no print at all. These are the strikes a "deep ITM for leverage" plan would pick.
- Single-name weeklies list Mon/Wed/Fri only (expiries 18, 20, 23, 25, 27 Nov); no 19 Nov or 24 Nov for NVDA, AAPL, TSLA, META, AMD; PLTR lists Fridays only. SPY lists every weekday. Check from the chain files. [S]
- The Monday and Wednesday weeklies are thin: 261123 at 0.70 delta, AAPL spread 3.0% vol 57 last print 77 min; NVDA 1.1% vol 679 last print 9 min; TSLA 3.0% vol 40; META vol 3 last print 187 min; AMD 3.1% vol 46 last print 94 min. 261125: AAPL 7.9%, TSLA 6.2%, AMD 6.7%, only NVDA tight (0.6%, vol 87). [S]
- Mid-cap earnings names stay at 8 to 26 percent spreads, as round 1 found. The 0.70 delta TGT call is 7.8 percent (about 18 bps of underlying to cross). Not rescued by being a stock in play.

Measured decay (replaces the 4/24 vs 4/6.5 theta bracket). I compared the same-strike ATM straddle mid on the 20 Nov expiry between the skeptic's 11:30 to 11:40 ET snapshot (/private/tmp/claude-502/-Users-cdg0001108-Documents-ws/d7645e1e-8d11-4460-881f-ec84c2026386/scratchpad/skeptic/cboe/) and my 13:42 to 13:53 ET snapshot, 2.2 hours apart, on names where the underlying barely moved: NVDA K152.5 7.55 to 7.33 (-3.0 percent, IV 80 to 79, underlying +0.27); TJX K144 4.43 to 4.20 (-5.1 percent, IV 49 to 48, underlying +0.82); INTU -0.2 percent; WMT +1.6 percent (IV rose). So mid-day decay on a 2-day-out weekly was about 3 to 5 percent of premium per 2.2 hours, roughly 1.5 times what the calendar clock implies (a 4/24 theta share) and about a third of what the trading-hours clock implies (4/6.5). I use calendar-clock theta times 1.5 as the central estimate and report the trading-clock figure as the upper bound. This is one pair of snapshots on one day, with IV drifting down 1 point; the late-afternoon leg (15:00 to 15:50), where decay is front-loaded, is unmeasured. [I from S data]

---

## 2. The option position equivalent to the live share position (Part A, item 2)

Live sizing: risk 1 percent of $100,000 = $1,000 to a stop of 0.5 x ATR(14), position cap 38 percent ($38,000). ATR(14) from Yahoo daily bars (https://query1.finance.yahoo.com/v8/finance/chart/<T>?range=2mo&interval=1d, pulled this session, bars through 18 Nov) [S]: NVDA 11.84 (7.75% of price), TSLA 17.93 (4.72%), AMD 49.28 (9.72%), AAPL 9.41 (2.67%), META 20.68 (3.38%), PLTR 9.75 (6.29%), TGT 6.07 (3.59%), TJX 4.83 (3.37%). These ATRs include recent gaps and are high; the strategy's filter would see the same.

Share position: AAPL 107 sh ($37.9k, cap binds, planned loss $503); NVDA 168 sh ($25.5k, 1% rule binds, loss $995); TSLA 98 sh ($37.8k, cap, $879); META 61 sh ($37.7k, cap, $631); PLTR 205 sh ($32.3k, $999); AMD 40 sh ($20.8k, $986). Share cost: $0.99 x 2 + $0.000166 x shares (about $2.0) plus 1 to 3 bps spread (I use 2 bps) = about 2.5 to 3.0 bps round trip.

Option version at the same share-equivalent delta (contracts = shares / (100 x delta), rounded; entry at the ask, exit at the bid; fees = 2 x (max(0.65n, 1.99) + 0.31779n), from 01-options-mechanics.md section 6 [S]; spread cost = n x 100 x (ask - bid); theta for 4 hours = quoted daily theta x 4/24 x 1.5; break-even move = (fees + spread + theta) / (delta-equivalent shares), shown in bps of the underlying, with the trading-clock upper bound after the slash). Nearest weekly 261120, calls (puts are within 1 to 10 bps of the calls except TGT/TJX/TSLA 261127; see pos2.py output):

| name | delta | contracts (delta-eq / target shares) | premium | fees RT | spread cost | theta 4h | break-even bps (central / trading clock) | shares |
|---|---|---|---|---|---|---|---|---|
| AAPL | .68 | 2 (137 / 107) | $1,180 | $5.3 | $30 | $41 | 16 / 28 | 2.5 bps |
| AAPL | .84 | 1 (84 / 107) | $1,005 | $4.6 | $35 | $13 | 18 / 24 | |
| NVDA | .68 | 2 (137 / 168) | $1,230 | $5.3 | $10 | $44 | 29 / 60 | 2.8 |
| NVDA | .84 | 2 (168 / 168) | $2,010 | $5.3 | $20 | $27 | 21 / 36 | |
| TSLA | .69 | 1 (69 / 98) | $1,315 | $4.6 | $15 | $45 | 24 / 49 | 2.5 |
| TSLA | .86 | 1 (86 / 98) | $2,355 | $4.6 | $85 | $26 | 35 / 46 | |
| META | .71 | 1 (71 / 61) | $1,960 | $4.6 | $30 | $62 | 22 / 43 | 2.5 |
| PLTR | .71 | 3 (213 / 205) | $2,250 | $5.9 | $120 | $70 | 58 / 89 | 2.6 |
| AMD | .70 | 1 (70 / 40) | $3,065 | $4.6 | $65 | $103 | 47 / 88 | 3.0 |
| AMD | .85 | 1 (85 / 40) | $5,150 | $4.6 | $375 | $62 | 99 / 120 | |
| TGT | .73 | 3 (218 / 221) | $1,590 | $5.9 | $120 | $43 | 45 / 62 | 2.5 |
| TJX | .73 | 4 (292 / 263) | $1,640 | $7.7 | $160 | $44 | 50 / 66 | 2.5 |

The 261127 weekly cuts theta by about two thirds but widens spreads: AAPL .69 16 bps, NVDA .69 24 bps, PLTR .71 44, TJX .69 66; deep ITM 261127 is 55 to 180 bps because of the 13 to 26 percent spreads. Puts: AAPL 261120 P d.67 20 bps, NVDA P d.71 30, TSLA P d.72 23, TGT P d.69 86.

Findings:
- Option break-even is 6 to 40 times the share break-even. The cheapest case on the whole table is AAPL 261120 at 16 to 18 bps, 6 to 7 times shares.
- Spread cost is small for AAPL/NVDA/TSLA (under $90) and the bill is theta plus the break-even needed by the delta. Fees are trivial ($4.6 to $7.7 per round trip) except that a 1-lot pays $2.31 a side, 2.4 times the per-contract rate at 5+ lots.
- Contract lumpiness defeats delta-matching on high-priced names: AMD one contract is 70 to 85 delta shares against a 40-share target (1.75 to 2.1 times the intended exposure), META 71 against 61, TSLA 69 against 98. A "matched" option position is really either over- or under-sized by up to 2x.
- One contract of AMD at 0.70 delta costs $3,065 (3.1 percent of equity), more than the 2 percent premium budget in section 9; at 0.85 it is $5,150.

---

## 3. The leverage argument and the edge needed (Part A, item 3)

Edge from the source paper.
- The paper is Zarattini, Barbon, Aziz, SFI 24-98 (opened and text-extracted from https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content). [S]
- Stop and R: R is 10 percent of the 14-day ATR (not 0.5 x ATR as in the live system). Net of $0.0035 per share commission. 2016 to 2023. Position sizing 1 percent risk with a 4x leverage cap (footnote 3: the cap binds, so IRR cannot be used to back out a per-trade edge).
- Average trade, 5-minute ORB, net of commission: -0.02R when opening-range relative volume is below 100 percent, +0.08R above 100 percent, +0.38R above 30x (Figure 4 text). The paper prints no total trade count, no average trade in dollars or percent, and no per-trade figure for the 15-minute variant.
- Strategy-level: 5m ORB + RelVol (top 20 by relative volume): total 1,637 percent, IRR 41.6 percent, Sharpe 2.81, hit ratio 48.4 percent, MDD 12 percent, alpha 35.8 percent, beta 0.00 (Table 2). 15m ORB + RelVol: 272 percent, IRR 17.4 percent, Sharpe 1.43, hit ratio 44.7 percent, MDD 11 percent (Table 3). Best-stock cumulative R tables show win ratios of 17 to 21 percent (NVDA 15-minute: +200R at 20 percent wins; TSLA/AMD/NVDA are among the best performers, Table 4): large rare winners with the 10 percent ATR stop.

Conversion to bps (inferred). Per-trade edge in price terms = R-edge x 0.1 x ATR%. For RV above 100 percent (0.08R): 0.008 ATR. At 30x (0.38R): 0.038 ATR. Using the ATR% above: AAPL 2.1 to 10 bps, NVDA 6.2 to 29, META 2.7 to 13, TSLA 3.8 to 18, PLTR 5 to 24, AMD 7.8 to 37. For the live 15-minute variant I haircut by IRR 17.4/41.6 = 0.42 (inferred and crude): AAPL 1 to 4 bps, NVDA 3 to 12, AMD 3 to 15. The live 0.5 x ATR stop differs from the paper's 10 percent ATR stop by a factor of 5; the paper notes expected value depends on the stop [23] but gives no figure for a 0.5 ATR stop, so the true live edge is unknown. The earlier worker (02) used about 11 bps for 0.38R at about 0.3 percent R; that equals about 0.038 ATR at a 3 percent ATR name, consistent with the top of my range. Round 1 (08) puts the SPY leg at 1 to 4 bps.

Algebra. Let e be the gross edge per trade in bps of underlying notional, c_s the share cost (about 2.5), c_o the option round-trip break-even from the table (14 to 100). Shares at notional x_s of equity: EV = x_s (e - c_s). Options at delta-notional x_o: EV = x_o (e - c_o) + convexity term.
- Equal delta (x_o = x_s): the option loses by x_s (c_o - c_s) for any e. Example NVDA 0.84 delta: $25.5k x (21 - 2.5) bps = about $47 per trade worse than shares. AAPL: $37.9k x (17 - 2.5) = $55. TSLA 0.69: $26.7k x (24 - 2.5) = $57. AMD 0.70: $20.8k x (47 - 3) = $92 (before the oversizing).
- Leveraged (x_o > x_s): the option version has higher EV only when e > c_o. Required gross edge: AAPL 16 to 18 bps, NVDA 21 to 36, TSLA 24 to 35, META 18 to 22, PLTR 46 to 60, AMD 47 to 100, TGT/TJX 45 to 100+. Against the 2 to 37 bps conversions above, the condition is met only by NVDA/TSLA/AMD in the top of the range (RV above about 20x, 5-minute variant) and never at the haircut 15-minute values. Compare cost per unit of added delta exposure: shares 2.5 bps, options 16 to 100 bps.
- Convexity term: positive only if realised vol over the hold exceeds the implied vol the option was bought at; implied is typically above realised (variance risk premium; Almeida et al. report ATM delta-hedged 0DTE calls with significantly negative average returns, secondhand via report 02). Stock-in-play days may be the exception because the breakout names already move more than average, but that is already inside the ATR and the stop.

Leverage in numbers (deep ITM, 261120 call, ask):
- AAPL C345 d.84: $1,005 per contract buys 84 delta shares ($29.7k) = 30 shares-notional per premium dollar.
- NVDA C143 d.84: $1,005 buys 84 shares ($12.8k) = 12.7x. TSLA C365 d.86: $2,355 buys 86 shares ($33.2k) = 14x. META C587.5 d.85: $3,170 buys 85 shares ($52k) = 16x. PLTR C148 d.83: $1,120 buys 83 shares ($13.1k) = 11.7x. AMD C475 d.85: $5,150 buys 85 shares ($44k) = 8.6x. [I from S quotes]
- The platform cap does not bind options ("Exception for Options: currently not included in this 40% limit; 1,000 contracts per contract", handbook, CONTEXT.md [S]). The 1.4x gross and 38 percent caps are this system's own limits (config), and whether they should count option delta is a design choice.
- $10,000 of premium buys $90k to $300k of notional.

Consequences of leverage (stop-out loss), the part the leverage story omits:
- An option position sized to delta-notional = X x equity loses about X x stop% when the underlying hits the 0.5 ATR stop, before decay and spread. Per the 1 percent rule the shares lose 1 percent. At X = 1 (equity-size delta exposure): NVDA 3.9 percent of equity per stop-out, AMD 4.7, PLTR 3.1, TSLA 2.3, META 1.7, AAPL 1.3. The 3 percent daily loss stop is breached by one stop-out on NVDA, AMD and PLTR, and three stop-outs reach the 10 percent kill switch. At X = 2: double. [I]
- In the simulation below the single-trade worst case at 1x-equity delta exposure is -$2.0k (AAPL), -$5.2k to -$6.1k (NVDA) and -$7.4k (AMD), against -$0.9k to -$2.0k for shares (this includes the 5-minute overshoot).

Monte Carlo sensitivity (sim2.py in the opt folder; all are inputs, not findings). Setup: 5-minute steps over a 4-hour hold; exit on the first step closing 0.5 ATR below entry, else at the end of the 4 hours; fat-tailed returns (3 percent of steps at 3x); entry Thursday 10:30 for a Friday expiry, option priced by Black-Scholes at an IV calibrated to today's mid, same IV at exit; entry at ask, exit at bid; share spread 2 bps; drift added as a fraction of ATR per 4 hours (0 = no edge, 0.05 ATR = about +37 to +45 bps gross at NVDA/AMD, +13 at AAPL; the paper's range is 0.008 to 0.038 ATR before the live-variant haircut); realised vol = 0.8 or 1.0 x implied; two clocks (calendar and trading-hours) for both pricing and variance so zero-drift options are fairly priced. Option P&L is per trade in dollars on the $100,000 account. "1x eq" means delta-notional of 100 percent of equity. "P12 at least 10%" = probability that 12 i.i.d. such trades (two a day for six sessions) sum to at least +10 percent of equity; "P12 at most -5%" likewise. Trading-clock, realised/implied 1.0, NVDA 0.84 delta (calendar clock gives similar signs, slightly smaller option losses):

| gross drift per 4h | shares (168) EV/trade | option matched (2) EV | option 1x equity (8 contracts, $7.8k) EV | P12 at least 10%: shares / option 1x / option 2x | P12 at most -5%: shares / 1x / 2x |
|---|---|---|---|---|---|
| 0 | -$5 | -$22 | -$84 | 0.00 / 0.18 / 0.29 | 0.04 / 0.38 / 0.46 |
| 0.05 ATR (about +37 bps) | +$89 | +$75 | +$305 | 0.00 / 0.30 / 0.44 | 0.02 / 0.25 / 0.31 |
| 0.10 ATR | +$180 | +$170 | +$687 | 0.01 / 0.43 / 0.58 | 0.01 / 0.15 / 0.20 |
| 0.25 ATR | +$468 | +$479 | +$1,923 | 0.07 / 0.84 / 0.91 | 0.00 / 0.01 / 0.02 |

At realised/implied 0.8 and trading clock the zero-drift option losses are about twice as large (1x equity: -$191 per trade; 2x: -$359). The AAPL 0.84 delta 1x-equity case (3 contracts, $2.9k) is milder: EV -$99 to -$137 at zero drift, +$6 at 0.05 ATR (+12.5 bps), P12 at least 10% only 0.00 to 0.01 at zero drift and 0.12 to 0.17 at 0.25 ATR (+61 to +64 bps). AMD 0.70 delta: matched (1 contract, oversized 1.75x) EV +$103 at 0.05 ATR vs shares +$87, but the 1x-equity version has a worst trade of -$7.3k. The matched-option EV is below the share EV at every drift up to 0.10 ATR in every NVDA and AAPL row; at 0.25 ATR NVDA ties (+$479 against +$468) while AAPL stays below (+$150 against +$222 to +$231). The cost gap is paid on every trade; convexity only offsets it when the drift is large.

Reading: more delta exposure buys proportionally more EV if and only if the edge is positive, and loses at about -$84 to -$359 per trade if it is zero. For the option to beat shares at equal exposure the edge has to be so large (0.25 ATR, 20 to 60 times the paper's average per trade) that the strategy would already be extraordinary.

---

## 4. Polled stops and the tail (Part A, item 4)

The watchdog polls every 5 minutes and there are no resting stops (CONTEXT.md). A share position can gap through its stop; a long option loses at most the premium. How large is the difference? Instant gap from entry, option repriced by Black-Scholes at the same IV and time (a lower bound on the option's remaining value: IV usually rises on a gap-down in stocks; it falls for the call), fees included (gap.py in the opt folder). Shares at the live size; options at the matched contracts:

| name, delta | shares | stop | option premium (the cap) | cap-binding gap (premium / delta / S) | gap -3%: share / option | -5% | -8% | -12% | -20% |
|---|---|---|---|---|---|---|---|---|---|
| AAPL .84 (1 ct) | 107 sh ($37.9k) | 1.3% | $948 | 3.1% | -$1,138 / -$736 | -$1,895 / -$911 | -$3,031 / -$952 | -$4,545 / -$953 | -$7,574 / -$953 |
| NVDA .84 (2 ct) | 168 ($25.5k) | 3.9% | $1,907 | 7.0% | -$768 / -$772 | -$1,279 / -$1,175 | -$2,046 / -$1,598 | -$3,068 / -$1,850 | -$5,112 / -$1,912 |
| NVDA .68 (2 ct) | 168 | 3.9% | $1,076 | 4.9% | -$768 / -$565 | -$1,279 / -$806 | -$2,046 / -$1,000 | -$3,068 / -$1,072 | -$5,112 / -$1,081 |
| AMD .70 (1 ct) | 40 ($20.8k) | 4.7% | $2,699 | 7.0% | -$627 / -$1,083 | -$1,044 / -$1,614 | -$1,669 / -$2,175 | -$2,503 / -$2,553 | -$4,170 / -$2,700 |

Findings:
- The option's cap only helps when the gap exceeds premium divided by delta, which is 3.1 to 10.4 percent of the share price for these 0.7 to 0.85 delta 2-day options. That is 1.3x (NVDA .68) to 2.3x (AAPL .84) the stop distance. Below that gap the option loses about as much as the shares, and for AMD (one contract is 1.75x the target exposure) it loses more than the shares up to a 12 percent gap.
- A 38 percent share position gapping 8 to 20 percent through a stop (halt and reopen, a news gap) loses 3.0 to 7.6 percent of equity (AAPL) or 2.0 to 5.1 percent (NVDA, 25.5k notional). The matched option loses 0.95 to 1.9 percent. So the cap saves about 1.2 percent (NVDA, 12 percent gap) to 6.6 percent (AAPL, 20 percent gap) of equity, and only in the extreme tail. How likely is a 12 percent-plus gap in a liquid mega-cap during regular hours between two 5-minute polls? Not measured. For mid-cap earnings movers, the stocks in play, it is far likelier, and exactly those names have unusable option spreads.
- The ordinary 5-minute overshoot is not what the option removes: in my simulation the shares' worst 5 percent of trades lose $1.0k to $1.2k (NVDA) against a planned $1.0k, and the matched option's p5 is about the same. The option removes a rare gap tail, and the premium is a cost you pay on every trade.
- If you size the option to a fixed premium instead of a fixed delta (say $1,000), the loss is capped at $1,000 but the delta exposure is just the elasticity (12x to 30x) times the premium; the stop-out loss then depends on the elasticity, and a stop at 0.5 ATR on a 30x-elasticity contract (AAPL .84) costs about 40 percent of the premium. The cap is a stop at -100 percent, which the 5-minute poll never needs.

---

## 5. Paper-account fills for options (Part A, item 5)

Documented (Moomoo pages I opened):
- "Simulated orders are matched to real trades in the market. Simulated trades can only occur after real transactions"; "If real transaction volume is less than the simulated order quantity, partial execution occurs", the remainder stays in the queue; net asset value is refreshed every 5 minutes; final ranking uses the closing prices of the last trading day; options capped at 1,000 contracts; ITM expiring options settle into shares for stock and ETF options. https://moomoo.com/us/support/topic4_633 [S]. The competition's own "volume x 20" ratio is in the handbook and https://www.moomoo.com/us/support/topic4_690 (cited in 01 [S]).
- Fill price: not stated on any page I opened [ND]. The US margin paper rules (https://www.moomoo.com/us/support/topic3_966, rule 17) describe a last-price-between-best-bid-and-ask check, with buys above the last price or sells below it matched; rule 7: multi-leg orders are limit only; the rule list says nothing about naked option shorts, only "covered calls and covered puts" for multi-leg; the paper system's data prevails over live (rule 10) [S].
- A search result summary says the AU and US option paper-trading rules read "Only limit orders are supported; positions can be closed at market price" (topic6_690, topic6_617) [2nd, not opened]. That conflicts with the MCP schema, which lists order_type 3 (market) for the sim order (01 [S]). Not resolved: test with a 1-lot first.
- Community reports of option fills in Moomoo or Futu paper trading: searched, none found [ND]. The only fill-quality thread surfaced was about IBKR paper trading (many market-on-open orders unfilled) and is not evidence about Moomoo.

What it means for a marketable-limit or market option order in a thinly traded strike [I]:
- Matching depends on real prints at or through your price. A buy limit at the ask fills when a real trade prints at or below it; since the cap is 20 x real traded volume, a single real print of 1 contract fills up to 20 contracts of paper order. For the 1 to 5 contract orders in my plan the quantity limit is almost never the constraint; the print and its price are. Deep-ITM and next-week strikes have last prints of 169 to 249 minutes ago (TSLA 261127 d.69: 169 min; AAPL 261127 d.86: 249; AMD 261127 d.85: 237; META 261127 d.84: 191) and META 261120 d.85 has none today. An order there can sit unfilled for hours, and the same for the exit.
- A failed exit is the dangerous half: an unfilled sell at 15:50 leaves the option open into the close. For a contract expiring that day, an ITM call is exercised after the close into shares; 2 contracts of NVDA 143C = 200 shares = $30k bought on margin, and 4 contracts of a $350 stock = $140k, above a $100k account (the 01 worked table [S]). For contracts expiring later, an open option carries overnight risk and theta. The existing "flat by 15:50" rule cannot be guaranteed for options unless the liquidity filter in section 9 is applied. Key the filter on prints (volume increase since the last cycle and last-trade age), not on quote size or open interest: META 261120 C587.5 shows a 1.9 percent spread and OI 0, and AAPL 261127 d.86 shows bid 16.95 / ask 19.40 on 10 contracts total.
- The paper fill is generous on size (20x) but unrealistic on price: it fills at a print rather than at the NBBO you would pay, which tends to make paper option results better than live, especially for spread cost. So the paper account understates real option cost; round 1 and this report's break-evens use quoted bid and ask, which is the live-like (conservative) assumption.

Does the multi-minute cycle make option entries worse than share entries? [I]
- Both lag by the same underlying move; the option adds spread widening and IV changes in the minutes after a breakout. Cycle at :00, :15, :30, :45 with a 13-minute timeout (08, schedules.json); orders land several minutes after the bar. A 5-minute underlying move of about 0.4 to 0.8 percent at the open (stock) is delta-scaled in the option, so the dollar slippage per delta share is the same, and the option pays an extra half-spread that is wider at the open than my afternoon quotes. With the share's 1 to 3 bps and an option half-spread of 0.5 to 2 percent of premium (3 to 12 bps of notional for 0.7 delta; more for mid-caps), options entries are worse in cost terms by about the break-even gap, not through the delay itself. Whether the MCP option quotes are real-time or delayed is [ND] (01, T3 test); delayed quotes would make a marketable limit at "ask" stale during fast moves.

---

## 6. Retail option buyers (Part B, item 6)

Bryzgalova, Pavlova, Sikorskaya, "Retail Trading in Options and the Rise of the Big Three Wholesalers" (Journal of Finance 78(6), 2023). I opened the 5 April 2022 working-paper PDF (https://conference.nber.org/conf_papers/f163907/f163907.pdf, text extracted locally). The journal version may differ (a search summary quotes a 12.6 percent spread, the working paper says 12.3 percent). [S for the April 2022 version]
- 50 percent of retail wholesaler (SLAN) trades are in options with under a week to expiry, average quoted bid-ask spread 12.3 percent.
- Retail aggregate performance at a 10-day holding assumption, November 2019 to June 2021 (Table 4): -$1.14 billion against +$5.48 billion for all options trades; losses concentrated in at-the-money or slightly ITM calls with under a week to expiry (Panel D: -$1.064 billion of the -$1.135 billion at 10 days; calls -$1.062 billion).
- Costs on top: indirect costs (effective half-spread x size) $4.13 billion for all SLAN trades and direct commissions about $0.77 billion. So of about $5.3 billion of total retail damage (raw loss plus indirect cost), about 78 percent is the spread. Note the text of the paper says "until June 2022" in the introduction and "June 2021" in Table 4 and the body; I use the table.
- Interpretation for this agent: the loss is about spread and short-dated ATM calls, which is exactly the design under discussion.

de Silva, Smith, So, "Losing is Optional: Retail Option Trading and Expected Announcement Volatility" (Review of Finance 2025, doi 10.1093/rof/rfaf052). The Stanford page I opened has no abstract. Via search summary [2nd]: retail losses of 5 to 9 percent on average and 10 to 14 percent for high expected-announcement-volatility events; the drivers are overpaying relative to realised volatility, wide spreads, and slow exits after the announcement. Retail buys options into earnings in names with media attention. I did not open the paper or its tables.

Beckmeyer, Branger, Gayda, "Retail Traders Love 0DTE Options... But Should They?" (SSRN 4404704, 30 March 2023 version) [2nd/S-via-CXO]. I opened the CXO summary page: retail lost about $70 million in total on 0DTE S&P 500 index options, January 2021 to February 2023, and the average daily net loss rose from about $184,000 to $358,000 after daily expirations began in May 2022 (the CXO page itself does not give the cost share). Search summaries disagree on the cost share ("about 60 percent of daily losses from transaction costs", versus ">$50 million of $70 million") and report 02/08 note three differing figures; I could not read the paper (SSRN returns 403). Cite the version date and treat the cost share as unreconciled.

Bogousslavsky and Muravyev, "An Anatomy of Retail Option Trading" (January 2024). I opened the CXO summary: 5,182 retail traders, 2.1 million trades, about $20 billion of trading, of which about $8.8 billion in options, January 2020 to December 2022, from a trading-journal dataset; the average retail option trade returned about -0.8 percent (whether that is net of spreads is not stated on the page); uncovered option sales averaged +21 percent. [2nd] A counter-weight: this sample (journaling traders) finds small average losses per trade against typical spreads of 5 to 20 percent, which is consistent with buyers earning roughly their cost back gross. It is not evidence that buying is profitable. I did not open the paper.

Context from Agarwal, Ghosh, Prabhala, Zhao, "Animal Spirits on Steroids: Evidence from Retail Options Trading in India" (24 November 2025 version, opened PDF) [S]: market-wide NSE data; retail lost about INR 506 billion ($6.3 billion) over the sample, losses growing with volume; "even before transaction costs", with day trades and 0DTE bets dominant; average loss per investor INR 109,900 (about $1,374). Different market, same pattern: short-dated directional option buying is a persistent, cost-driven loser.

Where the losses come from (all sources agree on the first two): (1) spreads and fees on short-dated, cheap options; (2) buying at implied volatility above what is realised (event premium, 0DTE variance premium); (3) holding and exiting badly (slow exits after announcements). Direction skill is not the main driver; the dominant driver is cost, which is what the section 2 break-evens measure.

---

## 7. LLM and AI agents trading options (Part B, item 7)

- LiveOption: Evaluating LLM Agents in Structured Option Trading with Nonlinear Payoffs, arXiv 2609.33470 (v1 27 September 2026, v2 25 October 2026; I opened the abstract page and the v2 PDF and extracted the text locally) [S]. It is a simulated benchmark (a reproducible environment with real-market-style execution) with three suites: portfolio overlay, event-driven earnings, and 0DTE intraday, with eight LLMs. Results: in the earnings suite all eight models have negative median returns; seven of eight have negative mean returns and profit factors below 1 (mean -1.81 percent to +0.40 percent, one model positive, with a negative median -0.68 percent); win rates 31 to 46 percent. In 0DTE (n = 102 episodes per model) mean returns -0.73 percent to +0.14 percent, win rates 25 to 47 percent, all medians negative, all bootstrap intervals include zero; 54 to 76 of 102 sessions lost for every model; replacing the nominal $0.0001 slippage with the observed median quoted half-spread of $0.0050 per contract removes all positive means and takes the pooled mean from -0.216 percent to -0.452 percent. Overlay: LLM agents underperform buy-and-hold for all eight models; they beat a mechanical 0.30-delta covered-call or protective-put rule on the covered call by 17.5 points but not on the hedge. The authors' conclusion: "current agents often fail to achieve competitive returns in most scenarios". Limitations: a simulator; episode returns on notional chosen by the benchmark.
- Alpha Arena (Nof1): Season 1 (to 3 November 2025) was six LLMs trading crypto perpetuals on Hyperliquid with $10,000 each: final Qwen3 Max +22.3 percent, DeepSeek +4.9, Claude -30.8, Grok -45.3, Gemini -56.7, GPT-5 -62.7 [2nd: https://decrypt.co/345006 and others]. Season 1.5 (19 November to 3 December 2025) used US tech stocks (Tesla, Nvidia, Microsoft, Amazon, Nasdaq-100 names), four formats including a 20x max-leverage format, and only one entry (Grok 4.20, +12.11 percent) was positive; the opened page (https://aihola.com/article/grok-wins-alpha-arena-trading) does not mention options at all. Neither season traded options. A second summary counts 6 of 32 accounts positive and a field loss of about a third [2nd, conflicting]. Nof1 Season 2 was described as "in preparation" in the results I found; no options season found.
- TraderBench (arXiv 2603.00285) has an options track that scores answers to decomposed option questions (P&L accuracy, Greeks accuracy), not trading P&L [2nd]. LiveTradeBench, Agent Market Arena (arXiv 2510.11695): stocks and crypto, no options [2nd].
- Verdict: live or simulated results for LLM agents actually trading options: LiveOption only. Live LLM-agent options competition results: not found.

---

## 8. Trading contests and what the winners held (Part B, item 8)

Evidence (limited, mostly broker promotion; nothing audited):
- Moomoo options paper-trading challenge, from the Moomoo community page https://www.moomoo.com/community/feed/check-in-on-our-option-paper-trading-challenge-s-top-114890423468038 (opened) [S]: about 12,100 participants over six weeks; more than 3,650 had a positive weekly return in the last week; over 3,390 had positive returns across the whole challenge (about 28 percent of 12,100 if every participant is counted; the page does not say how many placed a trade). Most traded option overall: TSLA; last week: OPEN. Prize winners and their returns and holdings are not disclosed on the page. No blow-up count.
- Moomoo Australia stock paper-trading competition analysis (opened, https://moomoo.com/community/feed/competition-analysis-who-jumped-onto-the-leaderboard-of-us-stocks-113111005397398) [S]: the top two weekly performers held NVDA puts (strikes 100 and 105, expiring 6 September), one closing early and one holding to expiry and exercising; the third did 160-plus trades in a week, mostly intraday, no option mention. No participant count, no distribution, no blow-up data. Anecdote.
- A Moomoo AU Season 2 US-stocks champion reported 235 percent total return as of 5 August, "focus on options and day trading" [2nd, search snippet]. A Benzinga account of a 2016 contest says options went from about 20 percent to 64 percent of trades over its course [2nd, search snippet].
- U.S. Investing Championship (real money, audited by the organisers): the "enhanced growth" divisions allow long options and futures; winners in 2024 and 2025 were in or near those divisions, with J Law at 353.9 percent in 2024 saying "this means I have to use leverage" [2nd]. For the first nine months of 2026 an article derived from the organiser's interim release says 85 of 712 competitors were profitable (about 12 percent), and describes the $20K to $1M enhanced-growth leader (1,919.5 percent) as trading options on volatility-contraction breakouts with fixed-dollar risk [2nd, https://briefglance.com/articles/the-12-club-lessons-from-the-2026-us-investing-championship; the organiser's own Business Wire page returned 403, so unverified]. It gives no blow-up count.
- Mutual-fund tournament literature (Brown, Harlow, Starks 1996, Journal of Finance 51(1)): fund managers behind in a calendar-year tournament take more risk; the literature is mixed on whether it exists once idiosyncratic correlation is controlled [2nd, search summary only].
- Share of option-heavy entrants who blew up: not found. Winner concentration in options: supported by the Moomoo AU analysis (two of three top weekly performers) and the USIC enhanced division, but both are survivor-biased and neither reports the losers.

Separation: evidence = contests' published participant counts (about 28 percent of the Moomoo option challenge positive; 12 percent of USIC entrants profitable); anecdote = individual winners' holdings (NVDA puts, VCP breakout options). The positive-return share in a short contest with fat-tailed payoffs is exactly what a mean-negative, high-variance strategy produces, so it supports "winners are often option buyers" and "most option buyers lose" at once. The log of winners' positions does not identify expected value.

---

## 9. Design if you take variance on purpose (minimal, scriptable)

Premise: this is a purchase of variance with negative expected value. Do not call it an improvement on the shares leg in the write-up; label it a capped convexity sleeve with a disclosed cost. Everything below is buildable and testable in under a day with stdlib Python on quote_option_screen / quote_market_snapshot data, apart from the real-time-quote check (01, T3).

What to change in the system: add a separate option sleeve that fires only on a Leg 1 signal, never replacing the shares order, with its own limits block.

Underlyings (hard filter, evaluated per signal from the live chain, not a hard-coded list): the stock must pass the existing Leg 1 filter and also have relative volume of the opening bar at least 3.0 (the paper's gradient: 0.08R at 1x, 0.38R at 30x, -0.02R below 1x; [S]); stock price at least $100; and a contract that passes the chain filter below. On today's data the names that pass are AAPL, NVDA, TSLA and AMD only at about 0.70 delta in the nearest weekly; META (OI 38), PLTR (5 to 6 percent), TGT/LOW/TJX (8 to 26 percent), WMT/INTU fail. Both directions only after the short-selling probe (sim_trade_max_buy_sell, report 08 section 12) passes; puts do not need short permission, so long puts for short signals are allowed independently.

Contract choice:
- Type: call for long breakouts, put for short breakouts.
- Delta: 0.65 to 0.75, target 0.70. Reasons: at 0.85 the spread is 4 to 13 percent and prints are stale; at 0.50 theta per delta is 1.5x higher and the strike is not meaningful for a stop at 0.5 ATR.
- Expiry: the earliest listed expiry that is NOT today and has at least one full trading day after the entry day (so the contract can never be auto-exercised on our watch). On Thu 19 Nov that is Fri 20 Nov; on Fri 20 Nov the weeklies are 23 Nov (thin; only NVDA qualified in my data: spread 1.1 percent vol 679) so most names fail and skip; Mon 23 Nov: Wed 25 Nov (thin except NVDA); Tue 24 Nov: Wed 25 Nov or Fri 27 Nov; Wed 25 Nov: Fri 27 Nov (2 trading days; the 27 Nov close is 13:00 ET so the last day has a half session); Fri 27 Nov: do not trade options (0DTE half day, auto-exercise exposure). Single-name weeklies list only Mon/Wed/Fri, so the rule routinely lands on the thin Monday and Wednesday series.
- Liquidity filters from the chain (all must hold at the chosen strike): spread at most 3 percent of mid and at most $0.25; day volume at least 300 contracts; OI at least 500; volume increased by at least 1 contract since the previous cycle's snapshot (a real print inside the last 15 minutes; the paper engine fills only on real prints); bid size and ask size at least 10. With these, today's passers at the nearest weekly 0.70 delta are NVDA 148C (0.8 percent), TSLA 377.5C (1.1 percent), AAPL 350C (2.6 percent), AMD 500C (2.1 percent); META 602.5C fails on OI 38 and a 100-minute-old print.
- Entry: marketable limit at the ask (never market), one re-price to ask after one cycle, then cancel; if there is no fill, skip (do not chase; the share leg is the primary).

Premium budget (equity $100,000):
- Per trade: 2.0 percent of equity ($2,000) maximum premium, minimum 2 contracts so the exit can be scaled and fees per contract are the flat $0.97 rate rather than the 1-lot $2.31; names where 2 contracts exceed $2,000 are skipped (AMD at 0.70 delta, one contract is $3,065, so AMD is excluded).
- Per day: 3.0 percent ($3,000) of total premium, no more than 2 option positions open. A total loss of every premium in a day therefore equals the 3 percent daily loss stop and cannot jump past it. Across six sessions maximum premium at risk is about 18 percent if every position goes to zero, which it will not: a stop-out loses roughly delta x stop distance plus costs (about 0.7 to 1.3 percent per position), not 100 percent.
- Total option delta-exposure is whatever those premiums buy; for a $2,000 premium at 0.70 delta that is about $31k (NVDA, 3 contracts), $26.7k (TSLA, 1 contract, so below the 2-contract minimum and skipped), $72k (AAPL, 3 contracts, $1.75k premium, 0.72x equity). Count option delta toward the 1.4x gross cap in the risk check (decision, not a platform rule), or leave it outside and say so.

Exit rules:
- Same triggers as the shares leg on the underlying: 0.5 x ATR stop from the entry price, half-hour VWAP-cross, 15:45 time stop (earlier than the 15:50 flat rule to leave one retry cycle). Add a premium stop at option bid at or below 65 percent of the entry mid, checked by the 5-minute watchdog. All exits are limit sells at bid minus one tick, repriced each watchdog run until filled; at 15:45 the order is a limit at bid minus 3 percent.
- If the exit has not filled by 15:50 the position is carried and logged as a breach; because the expiry is never today there is no auto-exercise, only overnight and decay.

How to avoid auto-exercise: never hold an expiry that is today (rule above), flat by 15:45 to 15:50, never buy the contract expiring the same day (so 27 Nov: no options). Handbook: ITM options expiring that day are exercised after the close and the resulting stock can trigger a forced liquidation (01, section 5 [S]).

Cost in expected value, stated plainly:
- Relative to the equivalent shares: about $50 to $60 per trade at matched delta for AAPL, NVDA, TSLA (break-even gap of 14 to 22 bps on $25k to $38k), about $90 or more for AMD or PLTR. Twelve such trades cost about $0.6k to $0.7k (0.6 to 0.7 percent of equity) even if the underlying signal's edge is exactly the same.
- If sized at 1x equity delta instead: -$84 to -$191 per trade at zero edge (NVDA, simulation), about -$1.0k to -$2.3k over 12 trades (1.0 to 2.3 percent of equity), with a P12 at most -5 percent of 0.38 to 0.40 against 0.04 for shares. With a +37 bps gross edge: +$305 per trade, +$3.7k over 12 trades, and P12 at least +10 percent about 0.30.
- If the underlying edge is only the 2 to 12 bps the paper implies for the live variant, the option sleeve's expected P&L is negative at every size (section 3 algebra). It earns its keep only as a lottery ticket.
- Overall: the sleeve lowers expected total return by roughly $0.5k to $2k over the remaining six sessions against shares, in exchange for a higher chance of a top-3 outcome and a larger chance of a drawdown, and it needs an honest line in the risk write-up (the handbook says "A high-risk approach may score lower on strategy and risk management").

Ranked recommendations (all against round 1's "options dropped" position):

1. Keep options out of the live ORB leg by default (replace nothing). Evidence: section 2 and 3 tables, Bryzgalova et al., LiveOption. Effect: avoids -$50 to -$190 per trade versus matched shares. Build: none. Failure mode: the contest rewards variance and you give up the right tail.
2. Spend the variance budget in shares first: raise per-trade risk toward the 38 percent per-ticker cap (NVDA, PLTR and AMD are limited by the 1 percent rule, not the cap: NVDA 25.5k, PLTR 32.3k, AMD 20.8k of 38k) and add names up to the 1.4x gross cap. Cost 2.5 bps against 14 to 100 bps. Under one day with the existing risk_check. Failure mode: raises daily-loss stop risk; the 3 percent daily stop binds at about 3 stop-outs at 1 percent each.
3. If the user still wants convexity: build the capped sleeve in this section, shadow-log it first (one cycle, no orders) and log, for every Leg 1 signal, the best contract's spread, print age, volume and what the option would have returned, so the write-up has real data on the option leg (cost: a few MCP calls per signal; under a day with stdlib). Failure mode: the paper account fills at prints, so paper results flatter live cost; and filters will skip most signals, so the sleeve may fire only 0 to 3 times in the six sessions, an uninformative sample.
4. Do not use deep ITM next-week contracts or mid-cap earnings names for "leverage": spreads 8 to 26 percent and prints hours old (sections 1 and 5).

---

## 10. Ledger

Sourced by me this session [S]: Cboe chains (6 + 8 names, two pulls); skeptic's earlier Cboe snapshots (same folder); Yahoo daily bars (ATR); the ORB paper (SFI 24-98) text; the BPS working-paper text (April 2022) including Table 4; the Agarwal et al. India paper (Nov 2025 version); LiveOption v2 text; Moomoo pages topic3_966 and topic4_633; CXO pages on Beckmeyer et al. and Bogousslavsky-Muravyev; Moomoo community pages (options challenge stats, AU analysis); aihola Alpha Arena 1.5 page; briefglance USIC page; the round-1 reports 01 and 08.
Secondhand [2nd]: de Silva-Smith-So numbers; Beckmeyer cost share; Alpha Arena Season 1 returns; the Moomoo rules "only limit orders" wording; USIC 2024 and 2025 winners; Benzinga 2016; Brown-Harlow-Starks; NVDA/TJX 8-K dates (search-result URLs, not opened).
Inferred [I]: all break-evens (my arithmetic on quoted bid, ask, theta), the bps conversion of the paper's edge, the 0.42 haircut for the 15-minute variant, the simulation, the fill-price behaviour of the paper engine, the 20 to 249 minute print ages as a fill risk.
Not found [ND]: a public leaderboard or any prior-contest blow-up rate for option-heavy entrants; Moomoo or Futu community reports on paper option fills; the fill price rule for paper option orders; whether MCP option quotes are real-time; the live-variant (15-minute, 0.5 ATR stop) per-trade edge; Alpha Arena or any live LLM competition with options; TGT's and LOW's report dates re-confirmed this session.

Files: /private/tmp/claude-502/-Users-cdg0001108-Documents-ws/98a78d0e-5733-493e-aa6c-1278435ede21/scratchpad/opt/ (snap1, snap2, chain.py, table.py, pos2.py, decay.py, sim2.py, sim2.out, gap.py); extracted papers in /private/tmp/claude-502/-Users-cdg0001108-Documents-ws/98a78d0e-5733-493e-aa6c-1278435ede21/scratchpad/papers/ and /private/tmp/claude-502/-Users-cdg0001108-Documents-ws/98a78d0e-5733-493e-aa6c-1278435ede21/scratchpad/dl98/.
