# Strategy research, 18 Nov 2026 (ET)

Eight research reports on additional strategies for the simulated competition account, with a focus on options. This is research for a paper-trading competition. It is not investment advice. No order was placed and no Moomoo tool was called to produce it.

Read [08-skeptic.md](08-skeptic.md) first. It re-opened the primary sources and checked a real option chain. Where it disagrees with reports 01 to 07, it supersedes them.

| Report | Slice | Status |
|---|---|---|
| [01-options-mechanics.md](01-options-mechanics.md) | What the paper account can do with options | ISSUES. Several items need a live test |
| [02-long-option-directional.md](02-long-option-directional.md) | Long calls and puts on intraday signals | ISSUES. Price inputs wrong, see below |
| [03-short-premium.md](03-short-premium.md) | Credit spreads, condors, put-writes | ISSUES. Condor credit wrong, see below |
| [04-events-calendar.md](04-events-calendar.md) | Earnings, macro and holiday effects, 19 to 27 Nov | ISSUES. Earnings dates are from aggregators |
| [05-options-as-signal.md](05-options-as-signal.md) | Option data as a signal for the stock legs | ISSUES. Field names unverified live |
| [06-equity-etf.md](06-equity-etf.md) | Stock and ETF legs beyond the two in production | ISSUES. No independent replication of the top rule |
| [07-scoring-portfolio.md](07-scoring-portfolio.md) | Scoring on a six-day sample, sizing, risk ladder | ISSUES. Scoring formula is not published |
| [08-skeptic.md](08-skeptic.md) | Attack on the eight leading candidates | ISSUES. Supersedes the above where they differ |

## Corrections from the skeptic

- Reports 02 and 07 assumed SPY near 700 and implied volatility of 16%. A delayed Cboe snapshot on 18 Nov showed SPY at 728.37 and 28% to 34%.
- Report 07 priced a one-day ATM SPY option at $190 to $250. The snapshot showed about $528.
- Report 03 assumed a $0.60 credit for a $1-wide SPY iron condor. The snapshot showed $0.31. Its ORATS comparison is for a different structure (5-delta wings with a stop).
- Report 04 says SPY lists Monday, Wednesday and Friday expiries. They are daily.
- Report 05 used SPY near 741.
- Report 06 quotes 3.6 to 4.7 basis points per trade for the noise-area rule. The paper's own return and trade count imply about 2.1. The two figures do not reconcile inside the source.
- Report 04 quotes +0.39% for the day before Thanksgiving. The skeptic reproduced 0.32% for 1951 to 2025 and 0.24% for 2006 to 2025, with a t-statistic near 1 since 2005.

## Verdicts

| Candidate | Verdict |
|---|---|
| Noise-area momentum on SPY shares, merged with the last-half-hour leg into one SPY manager | Build, shadow first |
| Lock-in and stand-down ladder on cumulative return and drawdown | Build. Thresholds are guesses |
| Shadow logger for expected-move, day-before-Thanksgiving and gamma-sign signals | Log only, no orders |
| Dealer-gamma gate on the SPY leg | Drop. The SPY-only proxy is unvalidated |
| Long option in place of shares on SPY signals | Drop. Premium of $528 to $914 against a $45 planned stock loss |
| SPY 0DTE iron condor | Drop. Thin credit, four legged orders, sell-to-open undocumented |
| SPY beta hedge on the breakout basket | Drop |
| Long option on post-earnings gappers | Drop. Spreads of 11% to 33% on mid-cap reporters |

The helper scripts the reports mention stayed in a temporary directory and are not part of this repo.

## Round 2, 18 Nov 2026 (ET): improving the agents, stock selection, options for agents

Read [15-skeptic.md](15-skeptic.md) first. It checked the other four against the paper, a fresh option chain and the live journal, and supersedes them where they differ.

| Report | Slice | Status |
|---|---|---|
| [11-orb-tuning.md](11-orb-tuning.md) | The source paper's rules and sensitivities against the live leg | ISSUES. The paper reports few sensitivities |
| [12-which-stocks.md](12-which-stocks.md) | Which stocks trend intraday, scout scoring, earnings calendar | ISSUES. Pre-open score terms are inferred |
| [13-options-for-agents.md](13-options-for-agents.md) | Options in place of shares, and evidence on AI agents trading options | ISSUES. Edge is converted from a different variant |
| [14-llm-agent-design.md](14-llm-agent-design.md) | What LLM trading agents are good and bad at, latency redesign | ISSUES. Several papers seen as abstracts only |
| [15-skeptic.md](15-skeptic.md) | Attack on the leading recommendations | ISSUES. Supersedes the above where they differ |

### Verdicts

| Recommendation | Verdict |
|---|---|
| Morning robustness: persisted static inputs, fallback watchlist, fewer halts | Do now |
| Fresh quote at order time, date-based order key, in-flight marker | Do now |
| Funnel and shadow logger (per-hop timestamps, fill against range edge) | Do now |
| Forced watchlist inclusion of earnings reporters, market cap USD 5B or more | Do now |
| Tighter chase limit (0.3 stop-distances) | Shadow. It changes none of the three real entries |
| Minimum relative volume 2.0 | Drop. Day 1 would have had no trade |
| 45-second fast-trader agent | Drop. Double-order risk and loss of tool separation |
| Removing the risk-manager hop | Drop. Saves 2 to 4 minutes; the data fetch is the delay |
| Entry cut-off at 11:00 | Drop. Removes both day-2 trades |
| Options in place of shares | Shadow. Raises variance, lowers expected return |

`earnings_calendar_nasdaq_2026-11-17_to_27.json` is the calendar from report 12. Only Deere's date was confirmed on a company page.
