# Risk controls

Every limit is a number in `config/limits.json`, enforced by a script and covered by a test in `tests/test_rules.py`.

## Competition rules

| Rule | Limit | Enforced by |
|---|---|---|
| Single-stock exposure | 40% of account | `risk_check.py`, with our own cap at 38% of equity so slippage cannot breach it |
| Executed orders per day | 200 | `risk_check.py`, with our own budget of 60 |
| Open positions | 100 | `risk_check.py`, with our own cap of 8 |
| Minimum price | $1 | `rank_candidates.py`, `signal_rules.py`, `risk_check.py` (we use $5) |
| Minimum market cap | $500M | same three scripts |
| Instruments | US stocks, ETFs, options | Executor accepts only `US.` symbols. We trade no options |
| Dedicated paper account | Competition account only | Every account call checks `config/account.json` |
| No reset card | Never used | No agent has a tool for it |
| At least 3 distinct tickers | Over the competition | Reporter tracks the count daily |

## Our limits

| Control | Value | Script |
|---|---|---|
| Risk per trade | 2% of equity to the stop | `risk_check.py` |
| Position size | 38% of equity, and never above 40% of the starting balance | `risk_check.py` |
| Open positions | 8 | `risk_check.py` |
| Gross exposure | 160% of equity, 140% until 23 Nov. Margin is used. An all-short book at this size carries 80% maintenance margin, so a 3% losing day leaves about 17% liquidity and trips the 20% buffer. At 140% it left about 27% | `risk_check.py` |
| Minimum stop distance | 0.25% of price | `risk_check.py` |
| Entry windows | Leg 1 09:45 to 14:00 (11:30 on a half day), Leg 2 15:30 to 15:40 ET | `risk_check.py` |
| One position per symbol | No adding, no averaging down | `risk_check.py` |
| One entry per symbol per day | A symbol the Executor has entered today is not proposed again, including after a stop-out | `signal_rules.py`, from the day's plan file |
| Daily loss stop | Down 3% on the day: close everything, no new entries today | `stop_check.py` and `risk_check.py` |
| Kill switch | Down 10% from $100,000: close everything, halt until a human resets | `stop_check.py` and `risk_check.py` |
| Liquidity buffer | Equity minus maintenance margin below 20% of equity: kill switch | `stop_check.py` |
| Position stop | Price through the stop at a 15-minute check | `stop_check.py` |
| VWAP exit | Price across VWAP in the first ten minutes of each half hour, Leg 1 only | `stop_check.py` |
| End-of-day flatten | 15:50 ET, or 12:50 on a half day; one Watchdog run at each of :50 and :55, never two within the run timeout | `stop_check.py` |
| One close per position | Close key `wd-<date>-<symbol>`; a session that finds a working close with that key waits for it instead of sending another; the position, not the order history, decides whether a close is needed | execution skill |
| Closed market | Nothing is approved or traded on a date outside `config/calendar.json` | all three scripts |
| Second gate | The Executor re-runs `risk_check.py` and places only what its own run approves | Executor |
| Orphan position | A position with no stop on file is closed | `stop_check.py` |
| No closes before the open | Before 09:30 ET the Watchdog sends no close; the first run from 09:30 sends them | `stop_check.py` |

These values are design choices. They were raised on 18 Nov. The first three trades each risked about $250 on positions of 3% to 10% of the account, so a working signal moved equity by a third of a percent at most. On 23 Nov, after missed runs carried shorts over the weekend and equity fell to about $93,400, risk per trade went to 2% and the gross cap to 1.6x to give the last sessions a chance to recover. The paper allows 4x leverage. The daily stop still ends a session at a 3% loss, which two stopped trades now reach, and the 10% kill switch is unchanged.

## Drawdown response

1. **One position at its stop.** The Watchdog closes it at the next 15-minute check.
2. **Day down 3%.** The Watchdog cancels open orders and closes everything. The Risk Manager rejects every proposal for the rest of the day. Trading resumes the next session.
3. **Account down 10%.** The same, and the Watchdog sets `kill_switch.json` in the Memory Store. The drawdown check also runs inside the risk gate from the account's equity, so clearing the file alone does not resume trading.

## Kill switches

- **Automatic.** Drawdown or liquidity buffer, set by the Watchdog.
- **Manual.** Run `scripts/deploy.py kill-switch on`. Or pause the schedules in the Qoder console.
- **Checked by.** The Orchestrator at the start of each cycle, the Risk Manager in the gate, and the Executor before each order.

## Limits of these controls

- **Stops are polled, not resting.** Paper trading has only market and limit orders. A stop is checked every 5 minutes from 09:05 to 15:55, so a fast move can exceed the planned loss. At 2% risk per trade an overshoot costs four times what it did before 18 Nov.
- **A halted stock cannot be closed.** The 38% position cap bounds that loss, so one halted stock that gaps 25% costs about 10% of the account.
- **The liquidity figure is derived.** The paper account does not expose remaining liquidity. The buffer uses the competition's maintenance margin rates.
- **Order placement is not idempotent.** Each order carries a unique key in its `text` field, and the Executor looks for that key before sending.
- **Hand-off files are not authenticated.** Any agent can write to the Memory Store. See "What is not isolated" in [architecture](architecture.md) for what bounds that.
- **Stops depend on Memory Store timing.** The Watchdog reads stops the Executor wrote in another session. If writes are slow to appear, the Watchdog closes a fresh position as an orphan. That fails safe, but it would stop the strategy from working.
- **Tool isolation relies on Qoder permission policies.** Whether a child template keeps its own tool limits inside a scheduled coordinator run is documented for Managed agents and inferred for Forward templates.
