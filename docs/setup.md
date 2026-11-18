# Setup

Creates one environment, one identity, one memory store, five skills, seven templates and seven schedules on Qoder Cloud Agents (Forward mode). Nothing outside Qoder and Moomoo is needed at run time.

`scripts/deploy.py` has passed a dry run only. Watch the first real run step by step.

## 1. Accounts

- A Qoder account with Cloud Agents, and a personal access token from qoder.com/cloud/pat-keys.
- A Moomoo account registered for the challenge. In the Moomoo app open Discover, Paper Trade, Competition and switch to "Qoder AI Trading Agent Challenge Paper Trading Account". Trades in any other paper account do not count.

## 2. Moomoo vault

In the Qoder console, under Forward Mode:

1. Vault, Create, name it `moomoo-mcp`.
2. Add, custom MCP. Credential type **MCP OAuth**. MCP server URL `https://mcp.moomoo.com/mcp`. Leave the token and client fields empty.
3. Connect, sign in with your Moomoo ID, and approve.
4. Copy the vault id.

On the consent screen grant the least that works. See "Scopes" in [open questions](open-questions.md) and run that test before granting trade access.

## 3. Local settings

```bash
cp .env.example .env
```

Fill in `QODER_PAT` and `MOOMOO_VAULT_ID`. `.env` is ignored by git.

## 4. Confirm the Moomoo tool names

`config/moomoo-mcp-tools.json` was read from Moomoo's public tool catalogue, not from the live server. Connect any MCP client to `https://mcp.moomoo.com/mcp`, list the tools, and compare. If a name differs, fix it in `config/moomoo-mcp-tools.json` and `config/agents.json`.

## 5. Pin the competition account

In a Qoder session with the vault attached, call `sim_trade_account_list`. Find the entry with `account_type` 2. Put its `account_id` in `config/account.json`. It is bundled into the risk-check and execution skills when you deploy. Every agent refuses to act on any other account.

## 6. Choose models

`config/agents.json` uses the model id `ultimate` for every agent, the only id the Qoder docs name. List what your account offers with `GET /api/v1/forward/models` and put a cheaper model on the Orchestrator, Watchdog, Risk Manager and Executor. They follow fixed steps and run scripts.

## 7. Build and deploy

```bash
uv run --no-project --python 3.12 python -m unittest discover -s tests
```

```bash
uv run --no-project --python 3.12 python scripts/build_templates.py
```

```bash
uv run --no-project --python 3.12 python scripts/deploy.py apply --dry-run
```

```bash
uv run --no-project --python 3.12 python scripts/deploy.py apply
```

Created ids are saved in `.qoder-ids.json`. Running `apply` again updates the same resources. Each template is pinned to the skill version uploaded in that run, if the API returns one.

Pause every schedule in the console straight after the first deploy, then work through the checks below.

## 8. Checks before the first live cycle

Run these in order. Each one settles something the documentation leaves open.

1. **Memory Store timing.** Start a session on `trader-executor` and send: "Run `journal.py log` with agent `probe`, action `NOTE` and reason `timing test`, persist the journal file with the Write tool, then run `sleep 120` in the same turn." While it sleeps, start a session on `trader-reporter` and ask it to list `$STATE_DIR/journal/`. The probe file must be there. Only the Write tool persists; a Bash write is session-local, so this checks the Write-tool path the agents now use. If the file is absent, stops written by the Executor will not reach the Watchdog — the order-`text` fallback in [architecture](architecture.md) covers stops, but fix the persistence path before unpausing.
2. **Scout alone.** In a session on `trader-analyst`, send "Run the scout skill for today." A watchlist should appear under `watchlist/`. This also shows whether the agent finds the skill's `scripts/` and `config/` folders.
3. **Tool isolation.** Start a session on `trader-strategist` and ask it to call `sim_trade_input_order`. It must be refused.
4. **One tiny order.** Write a `signals.json` by hand with one proposal for `US.SPY`, run `risk_check.py` on it to produce `tickets.json`, start a session on `trader-executor`, and point it at the cycle folder. Confirm the order in the Moomoo app under the competition account, then close it.
5. **Watchdog.** Start a session on `trader-watchdog` and send "Run the watchdog check." It should write `day/<date>.json` and a journal line.
6. **Scheduled delegation.** Trigger `trader-scout` once from the console. Confirm the Orchestrator delegated to the Analyst and that the Analyst's own tool limits applied.
7. **Credits.** Read the credits used by steps 1 to 6 before unpausing anything. The Watchdog runs 84 times a session at a 5-minute interval, about 670 runs over the competition. If one run costs more than a credit or two, widen its interval in `schedules/schedules.json` or move its template to a cheaper model before unpausing.

Then unpause the schedules.

## Stopping

- run `scripts/deploy.py kill-switch on`, or
- pause the schedules in the Qoder console.

The Watchdog keeps running under the kill switch so it can still close positions. To stop everything, pause its schedule too, after confirming the account is flat.

## Changing things

| Change | Edit | Then |
|---|---|---|
| A prompt | `agents/<name>/system-prompt.md` | build, apply |
| A tool list, model or skill binding | `config/agents.json` | build, apply |
| A limit or strategy parameter | `config/limits.json`, `config/strategy.json` | run tests, apply. Config is bundled into the skills |
| A rule | the script under `skills/`, and its test | run tests, apply to upload the new skill version |
| A schedule | `schedules/schedules.json` | apply |
