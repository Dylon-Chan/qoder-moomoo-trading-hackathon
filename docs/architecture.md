# Architecture

![Architecture diagram](architecture.png)

The source is [architecture.drawio](architecture.drawio), which opens in draw.io or at app.diagrams.net. After editing it, regenerate the image with `scripts/render_drawio.py`.

## Shape

- **One coordinator, four children.** The Orchestrator is a Forward Template with a `multiagent` roster of Analyst, Strategist, Risk Manager and Executor. Qoder allows one level of delegation, so the children cannot delegate further.
- **Two independent agents.** The Watchdog and the Reporter run on their own schedules. A stuck trading cycle cannot block a stop or the kill switch.
- **State in a Qoder Memory Store.** Every scheduled run is a fresh session with no memory. One Memory Store is mounted read-write on all seven templates; agents persist files with the Write tool. See [state](state.md).
- **Rules inside the skills.** Each skill zip carries its scripts and the config they need, pinned to an uploaded version. No GitHub repo is mounted, and no agent holds a GitHub token.
- **Hand-offs are files.** A child does not see the coordinator's context. The Orchestrator tells each child which file to read and which to write.

## Why separate agents

Qoder fixes tool permissions per template, not per step. A single agent doing everything would hold order tools while reading news. Splitting the roles means:

- the agent that reads untrusted news (Analyst) cannot trade;
- the agent that decides entries (Strategist) never calls a news tool and cannot trade. It reads a watchlist of symbols and numbers, and the Analyst keeps news text in a separate notes file;
- the agent that approves (Risk Manager) cannot place orders;
- the agent that places orders (Executor) acts only on approved tickets.

Each template lists the Moomoo tools it may call as `always_allow` and every other tool in the catalogue as `always_deny`. Live-account tools (`trading_*`, `account_*`, `crypto_account_*`) are denied everywhere, and `scripts/build_templates.py` refuses to build a template that allows one.

## One trading cycle

1. **Scout, 09:00 ET.** Analyst screens liquid US stocks, ranks them by pre-market move times pre-market turnover, adds the catalyst, and writes the watchlist. A second scout slot at 09:20 runs only if the first left no watchlist.
   **Prepare, 09:30 ET.** Strategist stores each watchlist symbol's daily bars and opening-volume history, so the first entry cycle fetches only the opening bar. If there is still no watchlist, the Orchestrator copies the most recent earlier one: on 18 Nov three scout halts cost every cycle before 10:30. The entry rules test each name on today's bars, so a stale list cannot trade a stock that is not in play.
2. **Entries, 09:47 to 13:45 ET, every 15 minutes.** Each cycle the Strategist runs `signal_rules.py` on the day's list. Once a day, in the first cycle before 10:30 that ends with no proposal, it then snapshots the scout's 400-stock universe and adds up to six names that are busiest against their normal turnover since the open (`select_open.py`). The selection runs after the entry pass, so it never delays a trade. The added names are tested from the next cycle, and the list is then locked for the day. If there are no proposals the cycle ends. Otherwise the Risk Manager runs `risk_check.py`, and the Executor places what was approved.
3. **SPY leg, 15:30 ET.** The same three steps for the SPY last-half-hour trade. On the session before a market holiday a 15:35 cycle runs the holiday leg instead, the one position held overnight.
4. **Watchdog, 09:00 to 15:55 ET.** Runs `stop_check.py` and closes what it says to close. Four schedules cover the day and no two fire in the same minute: a 15-minute base (`*/15 9-15`), a fill at :05, :10, :20, :25, :35 and :40, and a third at :50 and :55 that carries the 15:50 and 12:50 flattens. The old half-day schedule is parked at 16:30 on 27 Nov, after the close, because the deploy script cannot delete a schedule; pause it in the Qoder console. On 18 Nov two schedules both fired at 15:50 and both sessions sent a close for the same position; the paper account rejected the second. A test now fails if two Watchdog runs start closer together than the run timeout, and the close key is `wd-<date>-<symbol>`, so a second session sees the first one's working order and waits.
5. **Report, 16:20 ET.** Reporter appends the day's equity, computes metrics, and writes the report.

## What makes an Orchestrator mistake harmless

- The Executor places only tickets that exist in `tickets.json` for the current cycle. If the risk step is skipped, there is nothing to place.
- The Executor runs the risk gate again itself and places a ticket only if its own run agrees.
- The Orchestrator passes paths, never content, so it cannot misquote a ticket.
- The Watchdog does not depend on the Orchestrator.

## What is not isolated

Tool access is isolated per agent. Files are not. Every agent can write anywhere in the Memory Store, and children in one coordinator session share a filesystem. An agent manipulated through something it read could forge a watchlist, a `signals.json` or a `tickets.json`.

What bounds the damage:

- Code, limits and the account pin are inside versioned skills, not in the store. A session can change its own copy, but not what the next session loads.
- The Executor re-runs the risk gate, so a forged ticket still has to pass every limit: size, exposure, entry window, daily loss stop and kill switch.
- The Watchdog reads the account directly and closes anything past its stop or past the loss limits.

The worst case is a small, limit-compliant paper trade in an eligible stock the rules did not pick.

## Timing between sessions

The trading cycle and the Watchdog are separate sessions that share the Memory Store. Only the Write tool persists a file to the store; a Bash or script write is session-local and is lost when the session ends (see [state](state.md)). Inside a cycle the children hand files to each other in a shared save folder, and the Orchestrator copies that folder into the store after the order, so saving never delays an entry. Agents outside a cycle (Analyst, Watchdog, Reporter) re-persist their own outputs with the Write tool. The Executor writes a position's stop to the plan file before it sends the order, because the Watchdog closes any position with no stop on file.

As a fallback that stays inside Qoder and Moomoo, the stop also rides in the entry order's `text` field (`<key> stop=<price> vwap=<0|1>`). The Watchdog runs `stops_from_orders.py` to merge those stops with the plan file, so a stop reaches it even if the plan file did not persist. The Watchdog cancels a symbol's open orders before closing it, so a slow close cannot be sent twice.

Scripts take the time in US Eastern from `zoneinfo` and the session type from their bundled `config/calendar.json`. No agent passes a time to a script.

## Fallback

If scheduled delegation proves unreliable, drop the Orchestrator and run the four children on staggered schedules that hand off through the same files. No file format changes.
