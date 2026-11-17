"""Generate agents/<folder>/template.json from config/agents.json.

Each template.json is a request body for POST /api/v1/forward/templates.
Values written as ${NAME} are filled in by scripts/setup_qoder.sh at deploy time.

Every Moomoo MCP tool an agent is not allowed to use is written out as
always_deny, because Qoder's default policy for unlisted tools is undocumented.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIVE_PREFIXES = ("trading_", "account_", "crypto_account_")


def env_name(folder: str) -> str:
    return folder.upper().replace("-", "_")


def moomoo_toolset(allowed: list[str], catalogue: list[str]) -> dict:
    unknown = sorted(set(allowed) - set(catalogue))
    if unknown:
        sys.exit(f"not in the Moomoo MCP catalogue: {unknown}")
    live = [t for t in allowed if t.startswith(LIVE_PREFIXES)]
    if live:
        sys.exit(f"live-account tools must never be allowed: {live}")
    return {
        "type": "mcp_toolset",
        "mcp_server_name": "moomoo",
        "configs": [
            {"name": t, "permission_policy": {"type": "always_allow" if t in allowed else "always_deny"}}
            for t in catalogue
        ],
    }


def build(agent: dict, defaults: dict, catalogue: list[str]) -> dict:
    folder = agent["folder"]
    body = {
        "name": agent["name"],
        "description": agent["description"],
        "model": agent["model"],
        "environment_id": "${QODER_ENV_ID}",
        "system": (ROOT / "agents" / folder / "system-prompt.md").read_text(),
        "max_tool_rounds": agent["max_tool_rounds"],
        "tools": [
            {
                "type": "agent_toolset_20260401",
                "enabled_tools": agent["builtin_tools"],
                "configs": [
                    {"name": t, "permission_policy": {"type": "always_allow"}} for t in agent["builtin_tools"]
                ],
            }
        ],
        "skills": [{"type": "custom", "skill_id": f"${{SKILL_ID_{env_name(s)}}}", "version": f"${{SKILL_VERSION_{env_name(s)}}}"}
                   for s in agent["skills"]],
        "github_repositories": {
            "repo": {
                "url": "${REPO_URL}",
                "authorization_token": "${REPO_READ_TOKEN}",
                "mount_path": defaults["repo_mount_path"],
            },
            "state": {
                "url": "${STATE_REPO_URL}",
                "authorization_token": "${STATE_REPO_TOKEN}",
                "mount_path": defaults["state_mount_path"],
            },
        },
        "environment_variables": defaults["environment_variables"],
        "metadata": {"project": "moomoo-qoder-challenge", "role": folder},
    }
    if agent["moomoo_tools"]:
        body["mcp_servers"] = [defaults["moomoo_mcp"]]
        body["tools"].append(moomoo_toolset(agent["moomoo_tools"], catalogue))
    if agent["moomoo_tools"] or "roster" in agent:
        # Vaults bind to the session, and a coordinator's session is what its children run in.
        body["vaults"] = {"${MOOMOO_VAULT_ID}": {"enabled": True}}
    if "roster" in agent:
        body["multiagent"] = {
            "type": "coordinator",
            "agents": [
                {"type": "agent", "template_id": f"${{TMPL_{env_name(child)}}}", "name": child} for child in agent["roster"]
            ],
        }
    return body


def readme(agent: dict, schedules: list[dict]) -> str:
    def bullets(items: list[str]) -> str:
        return "\n".join(f"- `{item}`" for item in items) if items else "None."

    triggers = [f"- `{s['name']}`: cron `{s['cron']}` (America/New_York), message \"{s['message']}\"" for s in schedules
                if s["template"] == agent["folder"]]
    lines = [
        f"# {agent['name']}",
        "",
        agent["description"],
        "",
        "| Setting | Value |",
        "|---|---|",
        f"| Qoder template name | `{agent['name']}` |",
        f"| Model | `{agent['model']['id']}`, effort `{agent['model']['effort']}` |",
        f"| Max tool rounds | {agent['max_tool_rounds']} |",
        f"| MCP server | {'`moomoo` at `https://mcp.moomoo.com/mcp`' if agent['moomoo_tools'] else 'None'} |",
        f"| Role in multi-agent | {'Coordinator of ' + ', '.join(agent['roster']) if 'roster' in agent else 'Child or standalone'} |",
        "",
        "## Triggers",
        "",
        "\n".join(triggers) if triggers else "None. The Orchestrator delegates to this agent.",
        "",
        "## Built-in tools",
        "",
        bullets(agent["builtin_tools"]),
        "",
        "## Moomoo MCP tools allowed",
        "",
        bullets(agent["moomoo_tools"]),
        "",
        "Every other Moomoo tool is set to `always_deny` in `template.json`.",
        "",
        "## Skills",
        "",
        bullets(agent["skills"]),
        "",
        "## Files",
        "",
        "- `system-prompt.md` is the system prompt. Edit this.",
        "- `template.json` is the request body for `POST /api/v1/forward/templates`. It is generated by",
        "  `scripts/build_templates.py` from `config/agents.json` and `system-prompt.md`. Do not edit it by hand.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    config = json.loads((ROOT / "config" / "agents.json").read_text())
    catalogue = json.loads((ROOT / "config" / "moomoo-mcp-tools.json").read_text())["tools"]
    schedules = json.loads((ROOT / "schedules" / "schedules.json").read_text())
    for agent in config["agents"]:
        folder = ROOT / "agents" / agent["folder"]
        (folder / "template.json").write_text(json.dumps(build(agent, config["defaults"], catalogue), indent=2) + "\n")
        (folder / "README.md").write_text(readme(agent, schedules))
        print(f"wrote {folder.relative_to(ROOT)}/template.json and README.md")


if __name__ == "__main__":
    main()
