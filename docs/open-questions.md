# Open questions

Nothing in this repo has run on Qoder or placed an order. These are the facts the documentation does not settle, with the check that settles each. The setup checks cover the first group.

## Blocks the first trade

| Question | Why it matters | Check |
|---|---|---|
| Are the live MCP tool names the same as the public catalogue? | Permission policies match on the raw tool name. A wrong name means a tool is neither allowed nor denied. | List tools from a connected client. |
| Scopes: do `sim_trade_*` tools need trade access? | Moomoo's consent page says that without trade access, orders run in simulation. Its changelog says simulated trading uses the trade scopes. If sim works without trade access, live tools are blocked at the credential, which is the stronger guarantee. | Authorise with market data only. Call `sim_trade_cash_info`, then `account_funds`. The second must fail. |
| Do child templates keep their own tool limits inside a scheduled coordinator run? | The design depends on it. Qoder documents it for Managed agents only. | Setup check 5. |
| Does a scheduled coordinator delegate at all? | Qoder says a roster does not force delegation. | Setup check 5. |
| Does the coordinator's vault reach its children? | Vaults bind to the session. The Orchestrator template enables the vault for that reason, though it declares no Moomoo server. | Setup check 5. |
| Is a Memory Store write visible to a session started moments later? | Resolved: only the Write tool persists a file; a Bash or script write is session-local and lost at session end. Agents re-persist script outputs with the Write tool, and stops also ride in the entry order's `text`. | Setup check 1 verifies the Write-tool path. |
| Is the Memory Store loaded into the agent's context, or only mounted as files? | The docs say sessions "receive the Store's Memory content automatically" and describe a file mount. If it is also put in context, every run pays for the whole store, and news text the Analyst saved would reach agents with order tools. | Read the first session's transcript in setup check 2. If so, move `.notes.json` files to a second store mounted on the Analyst and Reporter only. |
| Where do skill files sit inside a session? | The prompts run `scripts/` and `config/` from each skill's own folder and rely on the agent to locate it. | Setup check 2. |
| Can the vault be connected by OAuth for Forward mode? | The handbook describes it. The Qoder API docs describe the browser flow only for Managed vaults. | Setup step 2. |

## Affects behaviour

| Question | Current handling |
|---|---|
| Does a sell with no position open a short in the paper account? | The Executor sells to open a short. If rejected, it logs the rejection and Leg 1 becomes long-only. |
| Is there a tool for today's open orders? | None in the catalogue. The Executor uses `sim_trade_history_order_list` and matches orders whose `text` begins with the key. The Watchdog reads the same list to recover stops. Verify it returns same-day orders. |
| Can a partially filled order be cancelled? | Documented for status 2 only. The Executor logs a failed cancel and the Watchdog closes whatever filled. |
| What is the default time in force? | Not documented. All positions are closed the same day, and the Watchdog cancels open orders on any halt. |
| Does a 15-minute bar's time mark its open or its close? | Resolved: close time. The 09:30–09:45 opening range is the bar timestamped 09:45 ET (verified against the daily open and the 5-minute bars). The Strategist takes the first regular-session bar (09:45), not a 09:30 bar. |
| Does the screener row carry the 5-day average turnover the scout sorts by? | Unverified. The scout copies it into the universe file, or `null`. Without it the open selection ranks by the snapshot's `volume_ratio`, and without that it adds nothing and the day trades the pre-market list. The first live run on 20 Nov shows which: read `method` in `watchlist/<date>.open.json`. |
| Does one `quote_market_snapshot` call accept 400 symbols after the open, and does the first entry cycle still finish in its 12 minutes with up to six new names? | Unverified until the 20 Nov 09:47 run. The skill splits the call in two if refused. If the cycle runs long, the 10:00 cycle fetches whatever static data is still missing. |
| Is market data real time for this account, including pre-market? | The scout depends on pre-market fields. If they are empty the watchlist is empty and nothing trades. |
| How large is the historical-bar quota? | Not published. The Strategist fetches daily bars once per symbol per day and reuses them. |
| Is the 100 requests per minute limit shared across Qoder's outbound address? | Agents make few calls. On a rate-limit code they wait and never blindly resend an order. |
| Schedule timeout | Default is 5 minutes. Each schedule sets its own. The maximum is not documented. |
| Does Qoder cap `configs` entries per toolset? | Each Moomoo toolset lists all 104 tools. If rejected, list only the allowed ones and test what the default is. |
| Which field holds a skill's version in the upload response? | `deploy.py` reads `latest_version`. If absent, templates bind the latest version, which the handbook advises against. Check after the first deploy. |
| What does one Watchdog run cost in credits? | Not measured. At 84 runs a session this decides whether a 5-minute interval is affordable. |
| Is `tzdata` needed in the container? | Added to the environment's packages. The scripts fail loudly without a timezone database. |

## Expect on day one

- **Few entries.** Signals are checked every 15 minutes, and a breakout that has already run more than a quarter of an ATR past the range is skipped. Many breakouts will be skipped as too extended. Read the skip reasons in the journal after the first session before changing any parameter.
- **Leg 1 may be long-only.** If the paper account rejects a sell with no position, shorts are off.

## Not built

- **Notifications.** The Qoder docs list WeChat, WeCom, Feishu, DingTalk and Teams channels. The challenge handbook mentions Slack. The Reporter delivers its report as an artifact and commits it to the repo.
- **Dashboard.** The journal, equity curve and reports are structured for one. None is built.
- **Exact relative volume.** The script supports it. The Strategist uses the cheaper proxy by default.
- **Pre-market movers ranking.** Moomoo has a REST endpoint for it that is not in the MCP. The Analyst ranks a screened universe from snapshots.

## Research sources

- Qoder Cloud Agents: https://docs.qoder.com/cloud-agents/overview , multi-agents, permission-policies, vaults, and the Forward API pages for templates, schedules, identities, environments and skills
- Moomoo MCP tool catalogue: https://open.moomoo.com/api/biz/mcp/tools
- Moomoo API: https://open.moomoo.com/openapi.yaml , https://open.moomoo.com/api/overview/rate-limit.md , https://open.moomoo.com/mcp-docs/overview
- Moomoo agent hub: https://github.com/MoomooOpen/moomoo-agent-hub
- Challenge handbook: https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/
- Event page: https://luma.com/oezyv35j
