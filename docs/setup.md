# Setup

Creates one environment, one identity, five skills, seven templates and seven schedules on Qoder Cloud Agents (Forward mode).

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

## 3. Repos and tokens

Agents clone the default branch of each repo, so merge this work to `main` before deploying.

1. Create a second, private repo for state. Copy the contents of `state-template/` into its root and push.
2. Create a fine-grained GitHub token with Contents **read** on this repo. Agents mount code, config and skills with it and cannot change them.
3. Create a second token with Contents **read and write** on the state repo only.

## 4. Local settings

```bash
cp .env.example .env
```

Fill in every value. `.env` is ignored by git.

## 5. Confirm the Moomoo tool names

`config/moomoo-mcp-tools.json` was read from Moomoo's public tool catalogue, not from the live server. Connect any MCP client to `https://mcp.moomoo.com/mcp`, list the tools, and compare. If a name differs, fix it in `config/moomoo-mcp-tools.json` and `config/agents.json`.

## 6. Pin the competition account

In a Qoder session with the vault attached, call `sim_trade_account_list`. Find the entry with `account_type` 2. Put its `account_id` in `config/account.json`, commit and push. Every agent refuses to act on any other account.

## 7. Choose models

`config/agents.json` uses the model id `ultimate` for every agent, the only id the Qoder docs name. List what your account offers with `GET /api/v1/forward/models` and put a cheaper model on the Orchestrator, Watchdog, Risk Manager and Executor. They follow fixed steps and run scripts.

## 8. Build and deploy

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

## 9. Checks before the first live cycle

Run these in order. Each one settles something the documentation leaves open.

1. **Scout alone.** Start a session on `trader-analyst` and send "Run the scout skill for today." A watchlist file should appear in the state repo under `watchlist/`.
2. **Tool isolation.** Start a session on `trader-strategist` and ask it to call `sim_trade_input_order`. It must be refused.
3. **One tiny order.** Write a `signals.json` by hand with one proposal for `US.SPY`, run `risk_check.py` on it to produce `tickets.json`, start a session on `trader-executor`, and point it at the cycle folder. Confirm the order in the Moomoo app under the competition account, then close it.
4. **Watchdog.** Start a session on `trader-watchdog` and send "Run the watchdog check." It should write `day/<date>.json` and a journal line in the state repo.
5. **Scheduled delegation.** Trigger `trader-scout` once from the console. Confirm the Orchestrator delegated to the Analyst and that the Analyst's own tool limits applied.
6. **Credits.** Read the credits used by steps 1 to 5 before unpausing anything. The Watchdog runs 84 times a session at a 5-minute interval, about 670 runs over the competition. If one run costs more than a credit or two, widen its interval in `schedules/schedules.json` or move its template to a cheaper model before unpausing.

Then unpause the schedules.

## Stopping

- Set `"active": true` in `kill_switch.json` in the state repo and push, or
- pause the schedules in the Qoder console.

The Watchdog keeps running under the kill switch so it can still close positions. To stop everything, pause its schedule too, after confirming the account is flat.

## Changing things

| Change | Edit | Then |
|---|---|---|
| A prompt | `agents/<name>/system-prompt.md` | build, apply |
| A tool list, model or skill binding | `config/agents.json` | build, apply |
| A limit or strategy parameter | `config/limits.json`, `config/strategy.json` | run tests, push to `main`. Agents read config from the repo |
| A rule | the script under `skills/`, and its test | run tests, push to `main`, apply to upload the new skill version |
| A schedule | `schedules/schedules.json` | apply |
