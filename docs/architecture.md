# Architecture

![Architecture diagram](architecture.png)

The source is [architecture.drawio](architecture.drawio), which opens in draw.io or at app.diagrams.net. After editing it, regenerate the image with `scripts/render_drawio.py`.

## Shape

- **One coordinator, four children.** The Orchestrator is a Forward Template with a `multiagent` roster of Analyst, Strategist, Risk Manager and Executor. Qoder allows one level of delegation, so the children cannot delegate further.
- **Two independent agents.** The Watchdog and the Reporter run on their own schedules. A stuck trading cycle cannot block a stop or the kill switch.
- **Two repos.** Every scheduled run is a fresh session with no memory. Each agent mounts this repo read-only for code, config and skills, and a second state repo read-write. Each agent commits only the files it owns there.
- **Hand-offs are files.** A child does not see the coordinator's context. The Orchestrator tells each child which file to read and which to write.

## Why separate agents

Qoder fixes tool permissions per template, not per step. A single agent doing everything would hold order tools while reading news. Splitting the roles means:

- the agent that reads untrusted news (Analyst) cannot trade;
- the agent that decides entries (Strategist) never reads news and cannot trade;
- the agent that approves (Risk Manager) cannot place orders;
- the agent that places orders (Executor) acts only on approved tickets.

Each template lists the Moomoo tools it may call as `always_allow` and every other tool in the catalogue as `always_deny`. Live-account tools (`trading_*`, `account_*`, `crypto_account_*`) are denied everywhere, and `scripts/build_templates.py` refuses to build a template that allows one.

## One trading cycle

1. **Scout, 09:00 ET.** Analyst screens liquid US stocks, ranks them by pre-market activity, adds the catalyst, and writes the watchlist.
2. **Entries, 09:47 to 11:15 ET, every 15 minutes.** Strategist runs `signal_rules.py`. If there are no proposals the cycle ends. Otherwise the Risk Manager runs `risk_check.py`, and the Executor places what was approved.
3. **SPY leg, 15:30 ET.** The same three steps for the SPY last-half-hour trade.
4. **Watchdog, every 5 minutes, 09:30 to 16:00 ET.** Runs `stop_check.py` and closes what it says to close. Flattens everything at 15:50, or 12:50 on a half day.
5. **Report, 16:20 ET.** Reporter appends the day's equity, computes metrics, and writes the report.

## What makes an Orchestrator mistake harmless

- The Executor places only tickets that exist in `tickets.json` for the current cycle. If the risk step is skipped, there is nothing to place.
- The Executor runs the risk gate again itself and places a ticket only if its own run agrees.
- The Orchestrator passes paths, never content, so it cannot misquote a ticket.
- The Watchdog does not depend on the Orchestrator.

## What is not isolated

Tool access is isolated per agent. Files are not. Every agent can write anywhere in the state repo, and children in one coordinator session share a filesystem. An agent manipulated through something it read could forge a watchlist, a `signals.json` or a `tickets.json`.

What bounds the damage:

- Code, limits and the account pin are in the read-only repo, so the rules cannot be rewritten.
- The Executor re-runs the risk gate, so a forged ticket still has to pass every limit: size, exposure, entry window, daily loss stop and kill switch.
- The Watchdog reads the account directly and closes anything past its stop or past the loss limits.

The worst case is a small, limit-compliant paper trade in an eligible stock the rules did not pick.

## Timing between sessions

The trading cycle and the Watchdog are separate sessions with separate clones of the state repo. The Executor commits and pushes a position's stop before it sends the order, because the Watchdog closes any position with no stop on file. The Watchdog cancels a symbol's open orders before closing it, so a slow close cannot be sent twice.

Scripts take the time in US Eastern from `zoneinfo` and the session type from `config/calendar.json`. No agent passes a time to a script.

## Fallback

If scheduled delegation proves unreliable, drop the Orchestrator and run the four children on staggered schedules that hand off through the same files. No file format changes.
