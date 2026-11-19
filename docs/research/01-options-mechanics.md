ISSUES

# 01 Options mechanics in the Moomoo paper account (via the Moomoo MCP)

Slice covered fully from primary docs. Status is ISSUES because several items that decide strategy feasibility are not documented anywhere I could open (real-time vs delayed option quotes, sell-to-open in the paper account via the MCP order tool, short-option margin, 0DTE and XSP in paper, whether auto-exercise respects the 40% ticker cap). Each has an exact live test in section 9. Nothing was ordered and no Moomoo tool was called.

Labels: [S] sourced (URL opened by me), [I] inferred, [G] guess, [ND] not documented, must be tested live.

How I read the docs: the MCP tool catalog page (https://open.moomoo.com/api/biz/mcp/tools) is a 580k-character JSON dump of the same REST endpoints the MCP wraps. WebFetch returned it in 100k-character windows. Per-tool pages under https://open.moomoo.com/api/... gave the detail. Where the MCP wrapper could differ from the REST schema I say so.

---

## 0. Ten facts that matter most

1. [S] Option chain output has NO bid, ask, IV or greeks. It is a contract list only (code, strike, expiry, call/put, cycle). Bid/ask/IV/greeks/OI/volume come from quote_market_snapshot, or in one call for a whole filtered chain from quote_option_screen. https://open.moomoo.com/api/biz/mcp/tools
2. [S] SPX and NDX are NOT queryable. The option-chain and option-expiration docs say US..SPX and US..NDX "currently have no data available" and were removed from the index_option_type enum. XSP (1003), RUT (1020), VIX (1001), DJX (1007), XND (1022) are in the enum. https://open.moomoo.com/api/quote/derivatives/option-chain and https://open.moomoo.com/api/quote/derivatives/option-expiration
3. [S] sim_trade_input_order is single-leg only. Parameters: market, symbol, order_type (1 limit, 3 market), order_side (1 buy, 2 sell), qty, price, text, order_trade_time_type. No time-in-force input, no multi-leg input. https://open.moomoo.com/api/sim-trade/input-order
4. [S] Competition option fee is about $0.968 per contract per side, min commission $1.99 per order (about $2.31 for a 1-lot order). Round trip on a 1-lot is $4.62. (Section 6.)
5. [S] Fills need real tape volume: partial fill if real volume x 20 is less than order quantity (handbook section 7 and Moomoo US competition rules).
6. [S] Auto-exercise: ITM options expiring that day are exercised after the close. If funds are short the system may force-liquidate. A long SPY call held past the close becomes 100 shares per contract (about $75k per contract at SPY near $750). Flat-by-15:50 avoids this entirely. (Section 5.)
7. [S] Paper orders are DAY only (the history schema shows 0 = day, 1 = GTC but the paper FAQ says only day orders), limit and market only. No stops, no brackets. https://openapi.futunn.com/futu-api-doc/en/qa/trade.html
8. [S] 100 requests per minute per IP across quote, trading and sim-trading APIs. 15-minute option polling is far below that unless 7 agents burst together. (Section 7.)
9. [ND] Real-time vs delayed option quotes: docs say "real-time" for snapshot and combo quote but give no delay statement for options. LV1 OPRA is free if account assets exceed HKD 20,000. Handbook: "Available quote detail, such as bid-ask information, depends on your market-data access". Must test.
10. [ND] Short options in paper: the generic Moomoo paper rules say short selling is available for options and the position schema has negative qty and pstn_type 1 = short, but the MCP order tool has only buy and sell, and no document gives short-option margin. sim_trade_max_buy_sell returns max_sell_short_qty and required_im_short, which is a read-only way to find out.

---

## 1. Option quote tools: parameters and outputs

Source for all rows unless stated: https://open.moomoo.com/api/biz/mcp/tools (tool entries) and the per-tool REST pages named. All tools are listed in the local file /Users/cdg0001108/Documents/ws/qoder-moomoo-trading-hackathon/config/moomoo-mcp-tools.json (104 tool names, retrieved 2026-11-17). The 0DTE-specific REST endpoints (option-zero-dte-contract, option-zero-dte-screener, option-gamma-exposure, option-max-pain, iv-smile, option-chain-statistic) exist as REST pages but are NOT in that MCP tool list, so they are not callable via the MCP [S+I]. quote_option_screen can filter by days-to-expiry (left_day) instead.

| Tool | Parameters | Returns | Bid/ask | IV | Greeks | OI | Volume |
|---|---|---|---|---|---|---|---|
| quote_option_expiration_date (GET /quote/{symbol}/option-expiration) | symbol; index_option_type (index underlyings only); filter_standard ALL/STANDARD/NON_STANDARD; filter_expiration_cycles (e.g. MONTH,QUARTERLY) | expiration_list: strike_time (date), option_expiry_date_distance (days), expiration_cycle. Cycle values: MONTH, WEEK, END_OF_MONTH, QUARTERLY, WEEKMON, WEEKTUE, WEEKWED, WEEKTHU, WEEKFRI, N/A | no | no | no | no | no |
| quote_option_chain (GET /quote/{symbol}/option-chain) | symbol; start, end (expiry date range, inclusive); index_option_type; filter_standard | per contract: code (e.g. US.AAPL261120C275000), name, option_type, strike_price, strike_time, expiration_cycle, lot_size, option_standard_type, stock_owner. Max 20 expiry dates per call, nearest first | no | no | no | no | no |
| quote_option_screen (POST /quote/option-screen) | strategy (market_category_list, filter_group_list; groups ANDed, indicators in a group ORed); field_filter (choose output fields; default returns only volume, price, change_ratio, implied_volatility, option_id); sort_obj; next_key; limit (default 100, max 1000); request_exact_data | about 90 fields per contract: bid_price, ask_price, mid_price, bid_ask_spread, bid_volume, ask_volume, volume, turnover, open_interest, oi_day_chg, implied_volatility, history_volatility, delta, gamma, vega, theta, rho, itm_probability, buy_to_bep, left_day, strike_price, in_the_money, exercise_type, multiplier, plus chain and underlying fields (iv_rank, earnings) | yes | yes | yes | yes | yes |
| quote_market_snapshot (POST /quote/snapshot) | code_list, 1 to 400 codes; "subscription required" | bid_price, ask_price, bid_vol, ask_vol, option_implied_volatility, delta, gamma, vega, theta, rho, option_open_interest, option_net_open_interest, volume, option_strike_price, option_expiry_date_distance, option_type, option_contract_multiplier | yes | yes | yes | yes | yes |
| quote_stock_quote (POST /quote/stock-quote) | code_list, 1 to 400 | option_ex_data: implied_volatility, greeks, open_interest, net_open_interest, strike_price, expiry_date_distance, premium; volume. Bid/ask not listed | no | yes | yes | yes | yes |
| quote_option_volatility (GET /quote/{symbol}/option-volatility) | symbol (option code); query_time_period 1..5 (1w,1m,3m,6m,1y; default 2); hv_time_period 5..250 (default 30) | item_list time series: impliedVolatility, historyVolatility, volatilityPremium, timestamp; extra: average IV and text analysis | no | history only | no | no | no |
| quote_option_exercise_probability (GET /quote/{symbol}/option-exercise-probability) | symbol (option code); limit 1..1000 (latest first) | time series: strikeProbability, securityPrice, timestamp | no | no | no | no | no |
| quote_option_strategy (GET /quote/{symbol}/option-strategy) | symbol (US or HK equity/ETF, US index types too); strategy enum (1,2,4,6,7,8,9,11,13,14,15,16,100); expire_time; far_expire_time (required for 15, 16); spread; index_option_type; filter_standard | combo_list: callOptions and putOptions legs with code, optionStandardType, strikePrice | no | no | no | no | no |
| quote_option_strategy_spread (GET /quote/{symbol}/option-strategy-spread) | same enum, expire_time, far_expire_time | spread list and default spread (divided by 1e9). Schema declares no fields | no | no | no | no | no |
| quote_combo_option_quote (POST /quote/combo-option-quote) | combo_list[].legs[]: code, side BUY or SELL (caller must supply), quantity. US covered calls can include a stock leg via underlying_info | quote_list: price, bidPrice, askPrice, bidVolume, askVolume, volume, turnover, lastClosePrice, rspCode. Prices divided by 1e9. Explicitly excludes Greeks, IV, breakeven | combo bid/ask | no | no | no | combo volume |

Real time or delayed:
- [S] quote_combo_option_quote entry says it "describes real-time data" and needs login and real-time access permission for the market (https://open.moomoo.com/api/biz/mcp/tools, offset 480000 window).
- [S] snapshot and stock_quote entries call themselves realtime and subscription-required (same page).
- [S] Quotas page: for US equity and index options, total assets above HKD 20,000 gets "LV1 is free"; below threshold requires the OPRA Options LV1 real-time product. Subscription pool is shared between equities and options. No numeric option subscription limit is given. https://open.moomoo.com/api/overview/api-authority
- [S] The MCP FAQ says only that quote:read covers "real-time quotes", with no delayed-data statement: https://open.moomoo.com/mcp-docs/faq
- [ND] Whether THIS paper-trading login receives live or 15-minute delayed option data, and how stale the screen/snapshot values are. Handbook says bid-ask availability "depends on your market-data access" (https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/). Live test T3.

Recommended polling recipe [I]: per underlying per cycle, 1 call quote_option_expiration_date (cache, it changes daily), 1 call quote_option_screen with field_filter limited to code, bid_price, ask_price, bid_volume, ask_volume, volume, open_interest, implied_volatility, delta, theta, left_day, filtered by underlying and expiry, limit up to 1000. That returns everything the script needs in one call. Use quote_market_snapshot (400 codes per call) only to refresh a short list of held or candidate contracts.

---

## 2. sim_trade_input_order for options

Source: https://open.moomoo.com/api/sim-trade/input-order and the MCP tools page (offset 400000 window).

- Symbol format [S]: `MARKET.CODE`. The doc's own option example is `US.AAPL261120C275000` = underlying + YYMMDD expiry + C or P + strike x 1000 (275.000 dollars -> 275000, not zero padded in the doc examples). Also accepted without market prefix. [I] Do not build codes by hand: copy the `code` string from quote_option_chain or quote_option_screen output.
- Account/market [S]: `market` must equal the account's market_id from sim_trade_account_list. For the US margin paper account it is 100 ("US stock margin and short selling (US stocks, ETFs, options)"). Position and order records report market 2 for both stocks and options in this account type; market 3 (US options) appears in separate option-account schemas.
- order_type [S]: 1 = limit, 3 = market. Nothing else. No stop, stop-limit, trailing, IOC or bracket. Confirmed by the paper FAQ: "Only limit and market orders are available" and "Valid period is limited to day orders" (https://openapi.futunn.com/futu-api-doc/en/qa/trade.html). The live-trading tool (trading_order_place) has 21 order types, GTC, GTD, IOC, and MLEG, but it targets real accounts via account_authorized_trd_accs and is not the paper path.
- order_side [S]: 1 = buy, 2 = sell. The order-history schema shows side 3 = short sell and 4 = cover, and position qty goes negative with pstn_type 1 = short, so shorts exist in the data model. How a short is opened through the MCP (plain sell with no position? a different side code?) is [ND].
- Time in force [S]: not an input. History returns time_in_force 0 = day, 1 = GTC, null when not issued. Paper valid period is day only. Orders die at the close. 
- order_trade_time_type [S]: 0 unset, 1 regular session only, 2 include pre/post (US margin account). Listed options only trade in the regular session [I], so use 1.
- qty [S]: string, in contracts ("The unit of options and futures is contract", https://open.moomoo.com/api/trading/trade/place-order). The 1,000-contract cap per contract comes from the handbook, section 3.
- Modify [S]: sim_trade_modify_order needs both new_qty and new_price every time. Cancel works.
- Multi-leg [S]: not available in the MCP sim tool (no multi_leg_info parameter; MLEG exists only on trading_order_place). The paper-trading rules say multi-leg in paper supports only covered calls and covered puts, limit orders only (https://www.moomoo.com/us/support/topic3_966 rules 6 and 7). The handbook FAQ says multi-leg spreads are to be placed as separate leg orders, each counting toward the 200-order allowance. So every spread is two or four independent orders with legging risk [S+I].
- Sell to open (short options) [ND for the MCP]: the generic paper FAQ says "Short selling is available for options and futures" (https://openapi.futunn.com/futu-api-doc/en/qa/trade.html), but the handbook says short-selling terms apply to stocks and is silent on short options, and no page documents how the MCP opens one. Live tests T4 and T5.
- Margin for short options [ND]: Handbook and paper rules give margin only for stock: long 50% initial, 40% maintenance; short 60% and 50% (https://www.moomoo.com/us/support/topic3_966 rule 9; https://support.futunn.com/en/topic814 says plainly the page "does not describe margin requirements for short options"). The paper rules also warn that "margin calculations in the paper trading system could vary from that of real market trading" and that paper-system data prevails. Tool for the answer: sim_trade_max_buy_sell returns max_sell_short_qty and required_im_short for any symbol with a limit price (read-only).
- Paper hours [S]: regular trading hours for all markets, plus ETH for US stocks in margin paper accounts; no overnight. https://openapi.futunn.com/futu-api-doc/en/qa/trade.html

Defined-risk implication [I]: a long call or put needs no short permission and has max loss = premium paid, which suits a 15-minute watchdog. Short premium, naked or spread legs are the uncertain part; do not design strategies on them until T4/T5 pass.

---

## 3. 0DTE, daily expiries and index options in Moomoo US paper trading

What is documented:
- [S] Paper rules list "stock options, ETF options, and index options listed on exchanges" as tradable (https://www.moomoo.com/us/support/topic3_966 rule 2). Handbook: "Only U.S.-listed stocks, ETFs, and options"; settlement text covers "Index and stock options" (https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/). The handbook does not mention 0DTE. [S: "not mentioned" per my read of the full page, both halves.]
- [S] Moomoo live platform supports index options SPX, VIX, XSP, DJX, RUT, XEO, NDX, all European style, cash settled, ITM $0.01 or more auto-exercised by the OCC (https://www.moomoo.com/us/support/topic4_437). Moomoo shows a "Top 0DTE Options by Volume" list (https://www.moomoo.com/sg/learn/how-to-trade-0dte-options-on-moomoo?lang=en-us), which does not name underlyings.
- [S] Data API: option-expiration returns cycles WEEKMON..WEEKFRI, which is how daily weeklies appear (https://open.moomoo.com/api/quote/derivatives/option-expiration).
- [S] Index options in the data API: XSP = 1003, RUT 1020, VIX 1001, DJX 1007, OEX 1008, XND 1022 (mini-NDX). SPX 1002 and NDX 1004 are removed ("no data available"). Chain and expiration calls for index underlyings need index_option_type.
- [S] Index option fee in live is $0.50 per contract contract-fee; the paper schedule lists a single option fee set (Section 6), no separate index schedule.
- Daily expirations on the exchange side [S, third party and Cboe filings; conflicting]: Cboe's guide says SPY, QQQ, IWM have expirations every weekday (search result summary; I did not open the Cboe page); Cboe 2026 rule filings describe Mon to Thu expirations for SPY, IWM, QQQ with Friday handled separately; optionalpha lists SPY, QQQ, SPX, XSP, NDX as having daily options but omits IWM. https://optionalpha.com/learn/0dte-options-list (listed in search, not opened). Treat as unconfirmed for the competition week; the chain call settles it.

Verdict:
- ETF options SPY/QQQ/IWM chains with the nearest expiries: expected available [I]. Whether a same-day (0DTE) expiry appears in the PAPER chain and can be ordered is [ND]. Live test T1, T2.
- SPX and NDX: not available through the MCP quote tools [S]. Could they be ordered anyway? Unknown, but a strategy cannot be scripted without a chain, so treat as unavailable.
- XSP: chain and quotes available [S]; orderability in paper and its fee are [ND]. XSP is cash-settled with no stock leg, which removes the auto-exercise stock problem in Section 5 [I from topic4_437].
- Live margin note [S]: the live platform computes extra margin from about 3 hours before the close for options ITM or within 1% of the strike and treats options within 5 trading days of expiry as close-to-expiry (https://www.moomoo.com/us/support/topic4_220). Whether paper replicates this is [ND].

---

## 4. How paper fills option orders (volume x 20)

Rule text [S]:
- Handbook section 7: "An order will not be filled merely because its price condition is met; matching market volume must also be available." and "Where actual market trade volume multiplied by 20 is less than the order quantity, the order may be partially filled." Unfilled balance stays pending until matched or cancelled. https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/
- Same wording on the Moomoo US competition page: https://www.moomoo.com/us/support/topic4_690
- Generic paper rule 17 [S]: the engine checks whether the last price falls between best bid and best ask; buys above the last price or sells below it are matched and queued. https://www.moomoo.com/us/support/topic3_966
- Paper articles say paper trades "often get filled at the ideal price" and that liquidity/volatility may not be replicated: https://www.moomoo.com/us/learn/options-paper-trading

What it implies for illiquid strikes [I, flagged]:
- The cap is 20 x real traded volume, not 1 x. If the real tape prints only 3 contracts in the matching window, you can fill up to 60. So paper is MORE generous than reality for size, and is not a reliable test of real-market liquidity. A 10-lot at a strike that trades a few contracts a minute should fill in a cycle or two; a 50-lot at a strike with a handful of contracts a day may fill in pieces over hours.
- [ND] The exact window for "real market trade volume" (since order submission? per print? per second?), the fill price (your limit, the print, or the touch), and whether trades at or through your price are required. Live test T6.
- A limit order priced at the touch fills only when real tape prints occur between bid and ask. Wide-spread, thin strikes can sit unfilled or trade through. The stop-and-exit risk for a script is that a close order at the bid can be partially filled, leaving contracts open into the 16:00 close. Design rule [I]: only trade strikes with high volume and tight spread; check bid_ask_spread and volume from quote_option_screen before sizing; if an exit is partial, re-price and retry each cycle, and size so the leftover is survivable.
- Each cancel/modify cycle does not count toward the 200 executed-orders cap (handbook section 3: "Cancelled or amended orders are not included"), but each partial fill is an execution of an order; whether partial fills count as one or several executed orders is [ND].

---

## 5. Exercise and assignment in paper; worked SPY example

Rules [S]:
- Handbook section 5 (https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/): all ITM options expiring that day are auto-exercised after market close; if funds allow the underlying is bought or sold; if funds are short "the system will execute all possible transactions and may forcibly liquidate positions"; OTM expire worthless; index and stock options settle on the closing price of the expiry date. Section 9: value of options exercised on the final day counts in the final ranking.
- ITM threshold: paper rules say intrinsic value of $0.01 or more at expiry is exercised; stock/ETF options settle into shares, index options into cash (https://www.moomoo.com/us/support/topic3_966 rules 4 and 5).
- Live-platform reference: assignment of short options is random via the OCC; a short call assigned means delivering stock, a short put assigned means buying stock; no exercise fee is listed (https://www.moomoo.com/us/support/topic4_220). American-style ETF options can be assigned early [I from standard options rules; not sourced to Moomoo paper]. Paper-specific assignment handling is [ND]. The paper rules say options get no corporate-action adjustment (https://support.futunn.com/en/topic814).
- No exercise fee documented in the paper schedule [S: absent from https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/]; stock commission on the resulting stock position unknown [ND].

Worked example (arithmetic by me; inputs are illustrative):
- SPY: last close I could find is 754.37 on 13 Nov 2026 per a search snippet from Yahoo/financial sites (not independently opened). I use SPY = $750 and a call strike of $745 (ITM $5). Equity before expiry = $100,000 (premium already in equity).
- Exercising 1 call buys 100 shares at $745 = $74,500 and the shares are worth $75,000. Margin parameters from the competition: long initial 50%, maintenance 40%. Margin interest 4.8% a year.

| Contracts exercised | Stock bought at strike | Stock value at $750 | Initial margin (50%) | Maintenance (40%) | Equity $100k vs requirement | Margin loan interest per day (4.8%) | Result [I] |
|---|---|---|---|---|---|---|---|
| 1 | $74,500 | $75,000 | $37,500 | $30,000 | passes | about $9.80 | Account holds 100 SPY, 75% of equity in one ticker, a cash balance of about -$74.5k |
| 2 | $149,000 | $150,000 | $75,000 | $60,000 | passes | about $19.60 | 150% of equity long SPY |
| 3 | $223,500 | $225,000 | $112,500 | $90,000 | fails initial, passes maintenance | about $29.40 | Handbook "if funds allow" test is undefined: initial or maintenance? [ND] |
| 4 | $298,000 | $300,000 | $150,000 | $120,000 | fails both | about $39.20 | Forced liquidation after exercise, at the next open or whenever the system acts |
| 10 | $745,000 | $750,000 | $375,000 | $300,000 | fails both | about $98 | Liquidation; losses are whatever the liquidation prices give |

Points:
- Exercise itself transfers intrinsic value into stock, so equity does not jump at exercise, but you now carry full-delta exposure into the next open. A 1% SPY gap on 2 contracts is $1,500, 1.5% of equity. Weekend carry costs three days of margin interest.
- The 40% single-ticker cap: the handbook exempts options but the resulting stock is stock. Whether exercise is blocked, forced-sold, or allowed is [ND]. Live test T8.
- A call buyer who is ITM at 16:00 is not "ITM at 15:50": the safe design is exactly the existing rule, all flat by 15:50 ET. That leaves ten minutes for retries if a close order is partial. A short call ITM at expiry is worse: assigned stock short (60% initial margin) [I].
- Index options (XSP) cash-settle: an ITM XSP call just credits (settlement - strike) x 100, no stock position (https://www.moomoo.com/us/support/topic4_437), so the equity-impact issue vanishes if XSP can be ordered in paper [I, ND for paper].
- ETF options expiring on a half-day: 27 Nov closes 13:00 ET per the handbook. Exercise after that close, results use regular-market closing prices (handbook section 9).

---

## 6. All-in fees

Primary source: handbook https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/ and the identical Moomoo US competition rules page https://www.moomoo.com/us/support/topic4_690:
- Commission: $0.65 per contract if premium above $0.10; $0.15 if premium $0.10 or below.
- Minimum commission: $1.99 per order.
- Platform fee: $0.30 per contract.
- Transaction activity fee: $0.00279 per contract.
- Regulatory fee: $0.015 per contract.
- Stocks: $0 commission, $0.99 per order platform fee, TAF $0.000166 per share sold (max $8.30 per trade).

Per contract per side = 0.65 + 0.30 + 0.00279 + 0.015 = $0.96779. For an order of n contracts: max(0.65n, 1.99) + 0.30n + 0.01779n. The $1.99 minimum applies to commission only (handbook words: "Minimum commission"); it binds at 3 contracts or fewer.

Source conflicts, flagged:
- The generic Moomoo US "US Margin Paper Trading Account" rules page lists a different regulatory fee: options regulatory fee $0.02915 per contract, SEC fee 0.0000229 x amount on sells (min $0.01), TAF $0.00279 per contract on sells only (https://www.moomoo.com/us/support/topic3_966, rule 15). The competition page and handbook say $0.015. Use the handbook (the competition governs) and treat $0.02915 as a +$0.014 per contract per side sensitivity (adds under 1.5%). Sensitivity column below.
- Live real-money retail fees are $0 commission and $0 platform fee on stock/ETF options with only pass-through fees; index options $0.50 per contract (https://www.moomoo.com/us/support/topic4_66). Not applicable to the competition paper account.
- TAF "sells only" vs both sides: handbook does not say. I charge it on both sides (conservative, difference $0.00279 per contract).
- SEC fee on sells (0.0000229 x notional) is not in the handbook list. On a $2,000 sale it is $0.05. Ignored.
- Whether the $1.99 minimum includes platform fee is not stated; I apply it to commission only. If it applied to the whole order, a 1-lot order would be $1.99 + 0.018 = $2.01 instead of $2.31.
- account_order_fees (the MCP fee-breakdown tool) targets real accounts, and the paper FAQ states "order fee and cash flow queries are unavailable" in paper (https://openapi.futunn.com/futu-api-doc/en/qa/trade.html). Fee verification = cash_info balance delta (test T5).

Worked table. Entry fee per side E(n) = max(0.65n, 1.99) + 0.31779n. Round trip = 2 x E(n). Percent = round trip / (premium x 100 x n).

Fee per order (one side):

| Contracts | Commission | Platform | TAF + regulatory | Fee per side | Round trip fee | Per contract per side |
|---|---|---|---|---|---|---|
| 1 | $1.99 (min) | $0.30 | $0.01779 | $2.31 | $4.62 | $2.31 |
| 5 | $3.25 | $1.50 | $0.08895 | $4.84 | $9.68 | $0.97 |
| 10 | $6.50 | $3.00 | $0.1779 | $9.68 | $19.36 | $0.97 |
| 50 | $32.50 | $15.00 | $0.8895 | $48.39 | $96.78 | $0.97 |

Round trip as a percent of premium paid (premium = price x 100 x contracts; holds fees on entry and exit, no spread cost):

| Contracts | Premium $0.50 ($ and %) | Premium $2.00 | Premium $5.00 |
|---|---|---|---|
| 1 | $50: $4.62 = 9.23% | $200: $4.62 = 2.31% | $500: $4.62 = 0.92% |
| 5 | $250: $9.68 = 3.87% | $1,000: $9.68 = 0.97% | $2,500: $9.68 = 0.39% |
| 10 | $500: $19.36 = 3.87% | $2,000: $19.36 = 0.97% | $5,000: $19.36 = 0.39% |
| 50 | $2,500: $96.78 = 3.87% | $10,000: $96.78 = 0.97% | $25,000: $96.78 = 0.39% |

Sensitivity with the $0.02915 regulatory fee: 9.29%, 3.93%, 2.32%, 0.98%, 0.93%, 0.39% in the matching cells (rounded), i.e. no change in conclusions.

Reading the table:
- At 5 contracts and up the fee is a flat $1.94 per contract round trip, which is 1.94 cents of option price. On a $0.50 option that is 3.9% of premium before the bid-ask spread; on a $5 option 0.39%.
- Use at least 4 contracts per order when trading, since a 1-lot costs $2.31 a side, 2.4 times the per-contract rate.
- Fee drag in underlying terms: break-even per share is $0.0194 for 5 or more contracts, $0.0462 for a 1-lot (round trip fee / 100 shares).
- A strategy making 20 round trips a day at 10 contracts pays 20 x $19.36 = $387 a day = 0.39% of $100k. Each order counts toward the 200-per-day executed limit.
- Premium at or below $0.10 changes commission to $0.15 per contract: per side fee for 10 contracts = max(1.50, 1.99) = $1.99 + $3.00 + $0.18 = $5.17, and for 50 contracts = $7.50 + 15 + 0.89 = $23.39.

---

## 7. Rate limits for polling an option chain every 15 minutes

- [S] https://open.moomoo.com/api/overview/rate-limit.md : three separate limits (request frequency, historical quota, subscription quota); "at most 100 requests per minute from the same IP" across quote, trading, crypto and simulated-trading APIs; the quote gateway may also count per user, per user and endpoint, per endpoint group, per endpoint, or globally, and the page gives no numbers for those. Rate-limited quote calls usually return HTTP 200, so check the body: code -11 or error.code "rate_limited"; Retry-After header gives seconds. Do not blind-retry writes (orders are not idempotent: check today's orders first, https://open.moomoo.com/api/sim-trade/input-order).
- [S] Per-endpoint caps: quote_option_chain max 20 expiries per call; snapshot and stock_quote max 400 codes per call; quote_option_screen limit max 1000 rows. Option history quota is counted per chain (market + underlying + expiry); strikes and call/put share one slot (https://open.moomoo.com/api/overview/api-authority).
- [S] Handbook: "No API request-rate limit is stated in the materials." Historical options data is not available through the MCP.
- [ND] Whether the hosted MCP at https://mcp.moomoo.com/mcp sits behind its own per-user limit, and whether the "same IP" is the cloud agent's or the MCP gateway's. The MCP docs (https://open.moomoo.com/mcp-docs/overview, /available-tools, /faq) contain no rate-limit text.

Budget [I]: per underlying per cycle, 3 to 6 calls (expiration cached, 1 screen call, 1 to 2 snapshot calls, optional combo quote). Five underlyings = about 15 to 30 calls per cycle = 1 to 2 per minute averaged over 15 minutes. Even 7 agents each making 30 calls in one minute would be 210 calls and would exceed 100 per minute if they share an IP and start together. Mitigation: one shared options-data step writes a JSON snapshot per cycle that all agents read; stagger agent start by about 20 seconds; handle -11 with Retry-After.

---

## 8. Constraints that follow for strategy workers (inferred)

- Options data need: use quote_option_screen for bid, ask, IV, delta, OI, volume in one call. Chain-only calls are useless for pricing.
- Execution: market or limit, DAY only, single leg; spreads are non-atomic. Credit spreads and iron condors depend on short-option permission and margin that are untested; debit spreads and long options are the safe design.
- Fees: only trades with a premium of $1.50 or more per contract (or an expected move per contract above about 4 to 5 cents beyond the spread) have fee drag under 1.3%; sub-$0.50 lottery-ticket 0DTE options lose 4% to 10% of premium in fees alone.
- Exercise: close every option position by 15:50 ET. If an exit is partial, escalate each cycle. Expiring ITM = stock position, may breach buying power.
- Liquidity: restrict to SPY, QQQ, IWM, large-cap single names near ATM; check bid_ask_spread and volume; 20x volume rule means paper fills size easily but it still demands real prints.
- Index: use XSP only after T2/T5 confirm chain and order; SPX and NDX are unavailable.

---

## 9. Live tests to settle every [ND] (read-only first, orders last)

Run in this order; all but T5 to T8 place no orders.

- T1 (daily and 0DTE listing): call quote_option_expiration_date with symbol US.SPY (also US.QQQ, US.IWM). Expect strike_time every weekday with expiration_cycle WEEKMON..WEEKFRI, and today's date present before 16:00 ET. Pass = today's date (0DTE) appears for each ETF.
- T2 (index): quote_option_chain US.XSP with index_option_type 1003 and start=end=today and tomorrow; then US.SPX with 1002 and expect -10 or an error. Pass = XSP returns contracts, SPX does not.
- T3 (real-time, bid/ask): call quote_option_screen with a strategy filtered to US.SPY, field_filter = code, bid_price, ask_price, bid_volume, ask_volume, volume, open_interest, implied_volatility, delta, left_day, limit 50; then quote_market_snapshot on the same top codes and quote_stock_quote on US.SPY. Pass = bid_price and ask_price both non-zero and bid < ask, snapshot update time within about 1 minute of wall clock during RTH, and option price moving consistently with SPY between two calls 2 minutes apart. Fail = bid/ask zero or timestamps 15 minutes old.
- T4 (short permission and margin, read-only): sim_trade_max_buy_sell on an ATM SPY call code, order_type 1, with a limit price at the ask; then the same on an ATM put. Read max_buy_back_qty, max_sell_short_qty, required_im_short, required_im_long. Pass = max_sell_short_qty above zero and required_im_short returns a number; that number is the short-option margin per contract.
- T5 (fees, sell-to-open, market order): in the paper account place a 1-lot order on a liquid contract, sell to close it, then compare sim_trade_cash_info balance before and after plus premium difference to the fee model ($2.31 per side expected). Also test (a) order_type 3 on an option, (b) a sell with order_side 2 on a contract you do not hold and read the position (negative qty means short is allowed), then buy it back, and (c) whether time_in_force on the order in sim_trade_history_order_list equals 0. Use a cheap, liquid contract; total risk is a few dollars of fees.
- T6 (volume x 20): place a 30-contract limit buy at the ask on a strike whose real volume is small (volume under 20 so far today) and a 30-contract buy on a high-volume strike. Poll sim_trade_history_order_list every minute for dealt qty and status 3 (partial). Record fill price relative to the limit, time to fill, and whether a partial fill counts as one executed order against the 200 cap.
- T7 (multi-leg): confirm sim_trade_input_order accepts only a single symbol; place a debit vertical as two legs, and check sim_trade_position_list and sim_trade_max_buy_sell afterwards to see whether margin treats the pair as a spread (required_im_short for the short leg before and after buying the long leg).
- T8 (exercise): buy 1 contract of an ITM, cheap-underlying ETF option expiring at the next Friday close (20 Nov 2026), for example a $10 to $20 ETF with listed weeklies, hold it through the close, then query sim_trade_position_list, sim_trade_cash_info and sim_trade_history_order_list the next morning. Record: stock position appears at strike price or at the close price; any exercise fee in cash_info; timing; whether the 40% per-ticker cap interferes. Notional is $1,000 to $2,000, not $75k. Run a second test with an XSP option if T2 and T5 pass.
- T9 (rate limit): run 30 option-screen calls in 60 seconds from one agent and 30 from a second at the same moment, looking for body code -11 and Retry-After. Skip if the polling budget in Section 7 holds.

---

## 10. Source list (all opened)

- https://open.moomoo.com/api/biz/mcp/tools (tool catalog, six windows read)
- https://open.moomoo.com/mcp-docs/overview , /available-tools (tool list shows "Loading..."), /faq
- https://open.moomoo.com/api/overview/rate-limit.md
- https://open.moomoo.com/api/overview/api-authority
- https://open.moomoo.com/api/quote/derivatives/option-chain
- https://open.moomoo.com/api/quote/derivatives/option-expiration
- https://open.moomoo.com/api/quote/derivatives/option-zero-dte-contract
- https://open.moomoo.com/api/sim-trade/input-order
- https://open.moomoo.com/api/trading/trade/place-order
- https://open.moomoo.com/openapi.yaml (1.5M characters; only the first 100k read, tag list only; not used for claims)
- https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/ (handbook, both windows read)
- https://www.moomoo.com/us/support/topic4_690 (competition paper rules, fees and matching)
- https://www.moomoo.com/us/support/topic3_966 (US margin paper trading rules)
- https://support.futunn.com/en/topic814 (same rules, Futu)
- https://openapi.futunn.com/futu-api-doc/en/qa/trade.html (paper FAQ: order types, hours, short selling)
- https://www.moomoo.com/us/support/topic4_220 (exercise and settlement, live)
- https://www.moomoo.com/us/support/topic4_437 and https://www.moomooapp.com/us/support/topic4_434 (index options)
- https://www.moomoo.com/us/support/topic4_66 (live retail fees)
- https://www.moomoo.com/us/learn/options-paper-trading ; https://www.moomoo.com/sg/learn/how-to-trade-0dte-options-on-moomoo?lang=en-us ; https://moomoo.com/us/support/topic4_219 (order types live)
- Search only (not opened): Cboe daily-expiration notes and optionalpha 0DTE list; SPY 754.37 close on 13 Nov 2026 from a search snippet. Treat as unverified.
- Not found: any Moomoo page stating delayed vs real-time for paper options, short-option margin in paper, 0DTE or XSP behaviour in paper, assignment handling in paper, exercise fees in paper, IndexOptionType enum in the MCP wrapper beyond the REST docs, MCP-level rate limits.
