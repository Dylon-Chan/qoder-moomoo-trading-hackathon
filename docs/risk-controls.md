# Risk controls

Every limit is a number in `config/limits.json`, enforced by a script and covered by a test in `tests/test_rules.py`.

## Competition rules

| Rule | Limit | Enforced by |
|---|---|---|
| Single-stock exposure | 40% of account | `risk_check.py`, and our own 15% cap is tighter |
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
| Risk per trade | 0.25% of equity to the stop | `risk_check.py` |
| Position size | 15% of equity | `risk_check.py` |
| Open positions | 8 | `risk_check.py` |
| Gross exposure | 100% of equity, so no margin | `risk_check.py` |
| Minimum stop distance | 0.25% of price | `risk_check.py` |
| Entry windows | Leg 1 09:45 to 11:30, Leg 2 15:30 to 15:40 ET | `risk_check.py` |
| One position per symbol | No adding, no averaging down | `risk_check.py` |
| Daily loss stop | Down 1% on the day: close everything, no new entries today | `stop_check.py` and `risk_check.py` |
| Kill switch | Down 4% from $100,000: close everything, halt until a human resets | `stop_check.py` and `risk_check.py` |
| Liquidity buffer | Equity minus maintenance margin below 20% of equity: kill switch | `stop_check.py` |
| Position stop | Price through the stop at a 15-minute check | `stop_check.py` |
| VWAP exit | Price across VWAP in the first ten minutes of each half hour, Leg 1 only | `stop_check.py` |
| End-of-day flatten | 15:50 ET, or 12:50 on a half day; dedicated watchdog runs at 15:50/15:55 (12:50/12:55 on the half day) | `stop_check.py` |
| Closed market | Nothing is approved or traded on a date outside `config/calendar.json` | all three scripts |
| Second gate | The Executor re-runs `risk_check.py` and places only what its own run approves | Executor |
| Orphan position | A position with no stop on file is closed | `stop_check.py` |

These values are design choices. Sharpe rewards steady days, so they are tighter than common day-trading practice.

## Drawdown response

1. **One position at its stop.** The Watchdog closes it at the next 15-minute check.
2. **Day down 1%.** The Watchdog cancels open orders and closes everything. The Risk Manager rejects every proposal for the rest of the day. Trading resumes the next session.
3. **Account down 4%.** The same, and the Watchdog sets `kill_switch.json` in the Memory Store. The drawdown check also runs inside the risk gate from the account's equity, so clearing the file alone does not resume trading.

## Kill switches

- **Automatic.** Drawdown or liquidity buffer, set by the Watchdog.
- **Manual.** Run `scripts/deploy.py kill-switch on`. Or pause the schedules in the Qoder console.
- **Checked by.** The Orchestrator at the start of each cycle, the Risk Manager in the gate, and the Executor before each order.

## Limits of these controls

- **Stops are polled, not resting.** Paper trading has only market and limit orders. A stop is checked every 15 minutes (more often in the morning), so a fast move can exceed the planned loss. Position sizes are small for that reason.
- **A halted stock cannot be closed.** The 15% position cap bounds that loss.
- **The liquidity figure is derived.** The paper account does not expose remaining liquidity. The buffer uses the competition's maintenance margin rates.
- **Order placement is not idempotent.** Each order carries a unique key in its `text` field, and the Executor looks for that key before sending.
- **Hand-off files are not authenticated.** Any agent can write to the Memory Store. See "What is not isolated" in [architecture](architecture.md) for what bounds that.
- **Stops depend on Memory Store timing.** The Watchdog reads stops the Executor wrote in another session. If writes are slow to appear, the Watchdog closes a fresh position as an orphan. That fails safe, but it would stop the strategy from working.
- **Tool isolation relies on Qoder permission policies.** Whether a child template keeps its own tool limits inside a scheduled coordinator run is documented for Managed agents and inferred for Forward templates.
