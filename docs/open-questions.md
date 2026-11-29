# Open questions

These were the facts the documentation did not settle before the first trade. The system then ran on Qoder Cloud Agents and the competition paper account from 17 to 27 Nov 2026, which settled most of them. Each answer cites the evidence. Evidence was read on 29 Nov 2026 from the Qoder API (`/templates`, `/sessions`, `/schedule_runs`), the decision log in [`submission/evidence/decisions.csv`](../submission/evidence/decisions.csv) and the Memory Store export in [`submission/evidence/memory-store/`](../submission/evidence/memory-store/).

## Settled by the live run

| Question | Answer | Evidence |
|---|---|---|
| Are the live MCP tool names the same as the public catalogue? | Yes. All 104 names in `config/moomoo-mcp-tools.json` exist live. Moomoo has since added three: `quote_unusual_capital`, `quote_unusual_derivatives` and `quote_unusual_technical`. No template allows them. | Live tool list from a connected client, 29 Nov |
| Can the vault be connected by OAuth for Forward mode? | Yes. One Forward vault with the Moomoo OAuth credential served every session. | 24 filled entries in the paper account |
| Does a scheduled coordinator delegate at all? | Yes. 142 Orchestrator sessions ran 171 child threads: Strategist 114, Risk Manager 26, Executor 21, Analyst 10. | `threads.json` of each Orchestrator session |
| Does the coordinator's vault reach its children? | Yes. The Executor placed orders as a child of the Orchestrator, whose template declares no Moomoo server. | Executor fills, e.g. ASTS short order 3308950 on 23 Nov |
| Do child templates keep their own tool limits inside a scheduled coordinator run? | Each child runs as its own thread on its own template, so its template's permission policy applies. No child tried a tool outside its list, so a refusal was never observed. | Thread `template_id` in each Orchestrator session |
| Is a Memory Store write visible to a session started moments later? | Yes, for files written with the Write tool. A Bash or script write is session-local. Agents re-persist script outputs with the Write tool, and stops also ride in the entry order's `text`. | The Watchdog read stops the Executor wrote, and recovered the SPY stop from order text on 17 Nov |
| Where do skill files sit inside a session? | Agents found each skill's `scripts/` and `config/` and ran them every cycle. | 4,706 journal lines written by the skill scripts |
| Are skills pinned? | Yes. Every template binds each skill to a fixed version id, so an upload cannot change a running agent. | `skills[].version` on all seven templates |
| Does Qoder cap `configs` entries per toolset? | No cap was hit. Templates listing all 104 Moomoo tools were accepted. | Seven templates active |
| Does a sell with no position open a short in the paper account? | Yes. Leg 1 traded both directions. | Short fills in ADI, NBIS, CLS, ASTS, MSTR and others |
| Is there a tool for today's open orders? | `sim_trade_history_order_list` returns same-day orders. The Executor matched orders by the key in `text`, and the Watchdog recovered stops from it. | Watchdog notes from 17 Nov |
| Can an unfilled order be cancelled? | Yes. The Executor cancelled two unfilled ZS entries after two minutes on 23 Nov. Cancelling a partly filled order never came up. | `CANCEL` rows on 23 Nov |
| Does a 15-minute bar's time mark its open or its close? | Its close. The 09:30 to 09:45 opening range is the bar stamped 09:45 ET. | Checked against the daily open and 5-minute bars |
| Does the screener carry the 5-day average turnover? | Yes. Every open selection ran with `method: turnover_share`, never the `volume_ratio` fallback. | `open selection` notes on 20, 23, 24 and 25 Nov |
| Does one `quote_market_snapshot` call accept 400 symbols after the open? | Yes. The open selection scored 380 names on 20 Nov and 354 on 23 Nov, and finished by 09:53 ET. | Same notes |
| Is market data real time, including pre-market? | Yes. The scout built a 20-name pre-market watchlist on every trading day from 18 Nov. | `watchlist/<date>.json` |
| Is the 100 requests per minute limit a problem? | Once. On 18 Nov the first bar requests were rate-limited and the Strategist's retries recovered all 20 symbols. | Strategist note, 18 Nov 11:08 ET |
| What does one Watchdog run cost in credits? | 6.10 credits at the median, 3,435 credits over 527 runs. That is about 510 credits for a full session at 84 runs, more than all trading cycles together. | Session `usage` |
| Schedule timeout | Two runs timed out on 20 Nov, at 09:00 and 11:00 ET. The longest Orchestrator session was active for 26 minutes. | `schedule_runs` errors |
| Is `tzdata` needed in the container? | It is installed in the environment, and every script ran on US Eastern time. | Journal timestamps |

## Found by the live run

| Question | Answer | Evidence |
|---|---|---|
| What happens when the Qoder account runs out of credits? | Scheduled sessions stop starting. The first run fails with `billing_error`, Qoder error 112, and every later run with HTTP 409, "cloud-agents-service rejected a request containing credentials". No agent can log it, because no session starts. It happened on 20 Nov from 15:20 ET, 24 Nov from 10:30 to 10:45 ET, and 25 Nov from 13:20 ET to the end. | `schedule_runs` errors. See [facts](../submission/facts.md) |

## Still open

| Question | Why it matters | Status |
|---|---|---|
| Do `sim_trade_*` tools need trade access? | If simulation works without trade access, live tools are blocked at the credential, which is a stronger guarantee than the template deny list. | Simulation worked with the vault's grant. Whether `account_funds` fails on the same credential was never tested. Every template denies live tools either way. |
| Is the Memory Store loaded into the agent's context, or only mounted as files? | If it is in context, every run pays for the whole store, and news text the Analyst saved would reach agents with order tools. | Not measured. The Watchdog's median cost per run did not rise as the store grew to 1,108 files, which suggests file access only. |
| What is the default time in force? | An order left open past the close could fill the next day. | Not documented. Every unfilled entry was cancelled within two minutes. |
| How large is the historical-bar quota? | A cycle could fail mid-run. | Not published. Never reached with one daily fetch per symbol. |
| What is the maximum schedule timeout? | A long Orchestrator cycle could be cut off. | Not documented. Each schedule sets its own. |

## Not built

- **Notifications.** The Qoder docs list WeChat, WeCom, Feishu, DingTalk and Teams channels. The challenge handbook mentions Slack. The Reporter writes its report to the Memory Store only.
- **A credit alarm.** Nothing watched the Qoder credit balance, which is how the 20 Nov flatten was missed.
- **Exact relative volume.** The script supports it. The Strategist uses the cheaper proxy by default.
- **Pre-market movers ranking.** Moomoo has a REST endpoint for it that is not in the MCP. The Analyst ranks a screened universe from snapshots.

The dashboard was built after the first sessions, in a separate repo: [trading-hackathon-dashboard](https://github.com/Dylon-Chan/trading-hackathon-dashboard).

## Research sources

- Qoder Cloud Agents: https://docs.qoder.com/cloud-agents/overview , multi-agents, permission-policies, vaults, and the Forward API pages for templates, schedules, identities, environments and skills
- Moomoo MCP tool catalogue: https://open.moomoo.com/api/biz/mcp/tools
- Moomoo API: https://open.moomoo.com/openapi.yaml , https://open.moomoo.com/api/overview/rate-limit.md , https://open.moomoo.com/mcp-docs/overview
- Moomoo agent hub: https://github.com/MoomooOpen/moomoo-agent-hub
- Challenge handbook: https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/
- Event page: https://luma.com/oezyv35j
