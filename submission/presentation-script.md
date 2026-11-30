# Presentation script

Sixteen slides, about eight minutes spoken. Numbers come from [facts.md](facts.md).

Rubric weights: risk-adjusted return 25%, Qoder and Cloud Agent usage 30%, strategy and risk design 30%, reusability and documentation 15%. The slide headers mark which criterion each slide serves.

---

## 1. Seven agents, one paper account, eight sessions

On screen:
- Moomoo x Qoder AI Trading Agent Challenge 2026
- A multi-agent day-trading system on Qoder Cloud Agents
- Your name, 30 Nov 2026

Say: "I built seven Qoder Cloud Agents that traded a simulated US account for eight sessions. Every trading decision comes from a tested script, not from the model. This talk covers what they traded, how they were kept safe, what the results were, and what broke."

## 2. Result in one slide (risk-adjusted return)

On screen:
- Final equity $95,221.63, −4.78% from $100,000
- Max drawdown 7.2% on closes, 7.5% intraday. The 10% kill switch never fired.
- 22 closed trades, 5 winners, profit factor 0.31
- Expectancy −0.47R a trade over 22 trades. −0.33R without the weekend carry

Say: "We lost money. The signal lost money too: five winners in 22 trades, and minus 0.47 R a trade. Take out the two shorts carried over the weekend and it is still minus 0.33 R, so the strategy lost on its own and the operations made it worse. The drawdown stayed inside the limits we set and the kill switch was never needed. The single largest loss was operational. On 20 Nov the Qoder account ran out of credits at 15:20, so the 15:50 flatten never ran. Two shorts that were winning at Friday's close were still open on Monday, when NVIDIA reinstated Jensen Huang before the open and AI stocks gapped up."

## 3. Thesis and edge (strategy and risk design)

On screen:
- Leg 1, opening-range breakout on stocks in play. A stock trading heavy volume at the open is being repriced on news and tends to keep moving in the direction of its first 15 minutes.
- The edge is the relative-volume filter. Without it the same breakout has a Sharpe of 0.48. With it, 1.43 for a 15-minute range (Zarattini, Barbon and Aziz, 2024, 2016 to 2023 backtest).
- Leg 2, SPY last half hour. If SPY is up from yesterday's close both at 10:00 and at 15:30, go long. Short if both are down. Gao, Han, Li and Zhou, JFE 2018.
- Leg 3, SPY over Thanksgiving. One pre-registered trade at 25% of equity with no margin.

Say: "Why 15 minutes when the paper's best is 5? The 5-minute version needs a resting stop 10% of ATR away. Paper trading has no resting stops, and a multi-agent cycle takes minutes. Fifteen is the shortest range the agents can act on reliably."

## 4. When the strategy is wrong (strategy and risk design)

On screen:
- A position is wrong when it hits its stop at 0.5 ATR or crosses VWAP against it.
- Leg 1 is wrong after 20 closed trades with negative expectancy after fees. Stop trading it and say so.
- Leg 2 has the same test, 20 trades.
- Eight sessions cannot confirm an edge. With a true Sharpe of 2, an eight-day estimate has a standard error several times larger.

Say: "I wrote the invalidation rule before the first trade. On 25 Nov Leg 1 reached 20 trades at minus 7.9 R. By its own rule it is invalidated, and the dashboard marks it that way."

## 5. Seven agents, split by permission (Qoder Cloud Agent usage)

On screen: `docs/architecture.png`, plus this table.

| Agent | Triggered by | Does | Moomoo access |
|---|---|---|---|
| Orchestrator | 10 cron schedules | Runs four steps, passes file paths | None |
| Analyst | Orchestrator | Scouts stocks in play | Quotes and news |
| Strategist | Orchestrator | Runs entry rules | Price bars |
| Risk Manager | Orchestrator | Runs the risk gate | Account, read-only |
| Executor | Orchestrator | Re-runs the gate, places approved tickets | Paper orders |
| Watchdog | Cron, every 5 minutes | Stops, loss caps, kill switch, flatten | Cancel and close |
| Reporter | Cron, 16:20 ET | Daily report and metrics | None |

Say: "Qoder fixes tool permissions per template, so I split the roles by what each agent may touch. The agent that reads untrusted news cannot trade. The agent that places orders acts only on tickets the risk gate approved, and it runs the gate again itself. The Watchdog runs on its own schedule, so a stuck cycle cannot block a stop."

## 6. One trading day (Qoder Cloud Agent usage)

On screen, as a timeline in ET:
- 09:00 scout, with a retry at 09:20
- 09:30 prepare, caching daily bars
- 09:47 to 13:45 entry cycles every 15 minutes. Strategist, then Risk Manager, then Executor.
- 15:30 SPY leg
- 09:00 to 15:55 Watchdog every 5 minutes. 15:50 flatten.
- 16:20 Reporter

Say: "Each run is a fresh session. State lives in one Qoder Memory Store mounted on all seven templates. Rules travel inside five versioned skill zips, pinned per template, so a later upload cannot change a live agent."

## 7. Risk controls (strategy and risk design)

On screen:

| Control | Value |
|---|---|
| Risk per trade | 1% of equity to the stop, 2% from 23 Nov |
| Position size | 38% of equity, under the competition's 40% |
| Gross exposure | 1.4x, 1.6x from 23 Nov |
| Open positions | 8 |
| Orders per day | 60, under the competition's 200 |
| Daily loss stop | −3% on the day: close all, no new entries |
| Kill switch | −10% from $100,000: close all, halt until a human resets |
| Liquidity buffer | Below 20% of equity: kill switch |
| End-of-day flatten | 15:50 ET, 12:50 on the half day |
| Live-account tools | Denied on every template, enforced at build time |

Say: "Every limit is a number in `config/limits.json`, enforced by a script and covered by a test. Three agents check the kill switch independently."

## 8. Built with Qoder, local and cloud (Qoder Cloud Agent usage)

On screen, two columns:
- Qoder Desktop: designed the agents, wrote the 5 skills and their rule scripts, the tests, the deploy script that builds and uploads templates and skills, and the dashboard.
- Qoder Cloud Agents: 7 Forward templates, a multi-agent roster, a Memory Store, a Moomoo OAuth vault, 15 cron schedules, versioned skill bindings, and a dashboard on Qoder Sites.
- 6,523 credits used through 26 Nov. The Watchdog alone used half.

Say: "Local Qoder is where the system was designed and tested. Cloud Agents is where it ran unattended for two weeks. The credit split taught me something: the five-minute Watchdog cost more than all the trading cycles together."

## 9. The dashboard (Qoder usage, documentation)

On screen: embed `submission/demo/dashboard-demo.mp4`, 2 minutes 32 seconds.

Say: "This is the trading evidence dashboard, recorded live on 20 Nov. It recomputes every figure from the agents' own records and the paper account's fills, rather than trusting the agents' summaries."

## 10. Equity and results (risk-adjusted return)

On screen: a line chart of the session closes from the facts sheet, and the metrics table.
- 17 Nov $100,345, 18 Nov $100,251, 19 Nov $100,251, 20 Nov $100,849, 23 Nov open $94,843, 23 Nov $96,521, 24 Nov $93,617, 26 Nov last snapshot $94,454, 27 Nov final $95,221.63.
- Leg 1 ORB: 20 trades, 5 winners, −7.87R, net −$5,979, invalidated.
- Leg 2 SPY close: 2 trades, both losers, −2.44R, net −$235.
- Net P&L from fills through 24 Nov is −$6,215. Equity fell $6,383. The fills explain all but $168.

Say: "The 23 Nov gap is the weekend carry through the Huang news, which I'll come back to. Every number here is recomputed from fill prices and the competition's fee schedule."

## 11. The decision log (documentation)

On screen:
- 4,706 journal lines, one per decision, rejections included
- Funnel: 130 scouted, 32 proposed, 39 approved, 24 filled, 22 exited
- Top skip reasons: relative volume below threshold 1,757, outside the top by pre-market activity 896, no breakout yet 387

Say: "Most of the log is the system saying no, and that is the point. Judges asked for what failed and why. Every skip carries the numbers behind it."

## 12. What worked

On screen:
- Splitting agents by permission. No agent with order tools ever read news text.
- Rules in scripts with tests. The model never decided a trade.
- The Watchdog's orphan rule. On 23 Nov it closed four positions that had no stop on file at 09:33.
- Drawdown stayed at 7.2% on closes, inside the 10% kill switch.
- Fixing from the log. The scout re-ranking and open selection came straight from skip reasons.
- The Leg 1 invalidation rule worked as written. It fired at 20 trades.
- The funnel shows 39 approvals against 32 proposals because the Executor's second gate logs its own approval.

## 13. What failed and why

On screen:
1. **Credits ran out, three times.** Every agent run is a Qoder session, and a session needs credits. On 20 Nov at 15:20 ET, 24 Nov at 10:30 ET and 25 Nov at 13:20 ET a run failed with a billing error, and every run after it was refused with HTTP 409. The 1,500 credits I topped up on Monday 23 Nov lasted about one trading day. The third time no run started again: no flatten, no Thanksgiving SPY leg, and DE and INSM were held unmanaged to the 27 Nov close.
2. **The missed 20 Nov flatten met the Huang news.** At Friday's close the ADI and NBIS shorts were up about $1,977. Before Monday's open NVIDIA reinstated Jensen Huang as CEO. NVDA opened 33% above Friday's close, NBIS 35% and ADI 12%. Closing them at 09:33 lost $3,722, −2.17R and −1.57R. Equity opened 23 Nov 5.96% below the 20 Nov close.
3. **I doubled risk after the loss.** On 23 Nov risk per trade went from 1% to 2% and gross from 1.4x to 1.6x to try to recover. On 24 Nov all seven trades lost and the day lost 3.01%. Raising risk after a drawdown is the mistake the risk design exists to prevent.
4. **Leg 1 was invalidated.** 20 trades, 5 winners, −7.87R. Stops are polled every 5 minutes, so six losses ran past 1R.
5. **The daily loss stop fired too late to matter.** On 24 Nov it fired at 15:56, after the 15:50 flatten had already closed everything.
6. **The dashboard misstated per-trade P&L.** It spread the weekend loss over 23 Nov's fills and showed a 45% hit rate. The Reporter's 18% was closer to the true 22.7%.

Say: "The common root is that every safety net was a scheduled session, and every session needed credits. When the credits ran out, no net existed, and the one weekend it happened was the weekend NVIDIA brought Huang back. A resting stop at the broker would have survived all of it, and the paper account does not offer one."

## 14. What I'd change

On screen:
- Budget credits like risk. The Watchdog used half of all credits. Alert at 80% of the balance, slow the Watchdog to 15 minutes, and flatten early when the balance cannot cover the close.
- Close before the close. Flatten at 15:30 with retries, not once at 15:50.
- A heartbeat check outside Qoder, alerting when no Watchdog run lands for 10 minutes.
- Never raise risk inside a drawdown. Make it a test that fails.
- Size for polled stops. Cap risk at half the planned figure until fills show the real slippage.
- Notifications. Post every halt to a channel, which this build never got to.

## 15. Reuse it (reusability and documentation)

On screen:
- Repo: [REPO_URL]
- `agents/<name>/`: system prompt and generated template for each agent
- `skills/<name>/`: SKILL.md and the scripts that hold every rule
- `config/`: limits, strategy, calendar, account pin
- `scripts/deploy.py apply`: builds templates and skill zips and deploys them. `kill-switch on|off` and `export` too.
- `tests/test_rules.py`: behaviour tests for every limit
- Python 3.12, standard library only

Commands:
```
uv run --no-project --python 3.12 python -m unittest discover -s tests
uv run --no-project --python 3.12 python scripts/deploy.py apply --dry-run
```

## 16. Disclaimer

Simulated paper trading in the competition account only. Not investment advice. Simulated results do not predict live returns.

Say: "Thank you. Happy to take questions."
