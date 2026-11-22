"""Create or update the Qoder Cloud Agents resources for this project.

    python scripts/deploy.py package             # zip each skill, with its config, into dist/
    python scripts/deploy.py apply --dry-run     # print every request, send nothing
    python scripts/deploy.py apply               # environment, identity, memory store, skills, templates, schedules
    python scripts/deploy.py kill-switch on --reason "manual stop"
    python scripts/deploy.py kill-switch off
    python scripts/deploy.py run trader-scout    # start one run of a schedule now, outside its cron slot
    python scripts/deploy.py export --out export # download the state (journal, reports) from the memory store

Reads QODER_PAT and MOOMOO_VAULT_ID from the environment or .env.
Created ids are kept in .qoder-ids.json so a second run updates instead of duplicating.
Not yet run against the live API: check the first real run step by step.
"""
import argparse
import datetime
import json
import os
import pathlib
import sys
import urllib.request
import uuid
import zipfile

import build_templates

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.qoder.com/api/v1/forward"
IDS_FILE = ROOT / ".qoder-ids.json"
SETTINGS = ("QODER_PAT", "MOOMOO_VAULT_ID")
TEMPLATE_ORDER = ["analyst", "strategist", "risk-manager", "executor", "orchestrator", "watchdog", "reporter"]
STATE_PREFIX = "trader/"
KILL_SWITCH_PATH = STATE_PREFIX + "kill_switch.json"
KILL_SWITCH_OFF = {"active": False, "reason": None, "set_at": None, "set_by": None}


def env_name(folder):
    return folder.upper().replace("-", "_")


def load_env():
    values = dict(os.environ)
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values.setdefault(key.strip(), value.strip())
    return values


def load_ids():
    return json.loads(IDS_FILE.read_text()) if IDS_FILE.exists() else {}


class Client:
    def __init__(self, token, dry_run=False):
        self.token, self.dry_run = token, dry_run

    def send(self, path, body=None, content_type="application/json", shown=None, headers=None, method="POST"):
        data = json.dumps(body).encode() if content_type == "application/json" and body is not None else body
        if self.dry_run:
            print(f"{method} {API}{path}\n{json.dumps(shown if shown is not None else body, indent=2)[:1500]}\n")
            return {"id": f"dry-run-{path.strip('/').replace('/', '-')}"}
        request = urllib.request.Request(API + path, data=data, method=method, headers={
            "Authorization": f"Bearer {self.token}", "Content-Type": content_type, **(headers or {})})
        with urllib.request.urlopen(request) as response:
            return json.loads(response.read() or b"{}")

    def get(self, path):
        return self.send(path, method="GET")


def package_skill(folder):
    """Zip a skill with the config files it needs, so it runs with nothing mounted."""
    wanted = json.loads((ROOT / "config" / "skill-config.json").read_text())[folder.name]
    out = ROOT / "dist" / f"{folder.name}.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.write(path, pathlib.Path(folder.name) / path.relative_to(folder))
        for name in wanted:
            archive.write(ROOT / "config" / name, pathlib.Path(folder.name) / "config" / name)
    return out


def multipart(archive_path):
    boundary = uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="{archive_path.name}"\r\n'
            "Content-Type: application/zip\r\n\r\n").encode() + archive_path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def fill(node, values):
    """Replace ${NAME} deploy placeholders in a parsed template. The system prompt is left untouched."""
    if isinstance(node, dict):
        return {fill(key, values): (value if key == "system" else fill(value, values)) for key, value in node.items()}
    if isinstance(node, list):
        return [fill(item, values) for item in node]
    if isinstance(node, str):
        for name, value in values.items():
            if value is not None:
                node = node.replace("${" + name + "}", value)
    return node


def memories(client, store_id, path_prefix=STATE_PREFIX):
    """Every memory under a path prefix, without content. The list endpoint pages 100 at a time."""
    found, cursor = [], ""
    while not client.dry_run:
        page = client.get(f"/memory_stores/{store_id}/memories?limit=100&path_prefix={path_prefix}{cursor}")
        found += page["data"]
        if not page["has_more"]:
            break
        cursor = f"&after_id={page['last_id']}"
    return found


def write_memory(client, store_id, path, content, overwrite=True):
    existing = next((m for m in memories(client, store_id, path) if m["path"] == path), None)
    if existing and not overwrite:
        return
    target = f"/memory_stores/{store_id}/memories" + (f"/{existing['id']}" if existing else "")
    client.send(target, {"content": content} if existing else {"path": path, "content": content})


def settings(dry_run=False):
    env = load_env()
    missing = [key for key in SETTINGS if not env.get(key)]
    if missing and not dry_run:
        sys.exit(f"missing settings: {', '.join(missing)}")
    return {key: env.get(key) or f"<{key}>" for key in SETTINGS}


def apply(args):
    # template.json is generated from system-prompt.md; rebuild so an edited prompt is never deployed stale.
    build_templates.main()
    values = settings(args.dry_run)
    ids = load_ids()
    client = Client(values["QODER_PAT"], args.dry_run)

    def ensure(key, path, body, **kwargs):
        existing = ids.get(key)
        result = client.send(f"{path}/{existing}" if existing else path, body, **kwargs)
        ids[key] = existing or result["id"]
        if not args.dry_run:
            IDS_FILE.write_text(json.dumps(ids, indent=2) + "\n")
        return ids[key]

    values["QODER_ENV_ID"] = ensure("environment", "/environments", {
        "name": "trader-env", "description": "Paper-trading agents",
        "config": {"type": "cloud", "packages": {"pip": ["tzdata"]}}})
    identity = ensure("identity", "/identities", {
        "external_id": "moomoo-qoder-challenge", "name": "Trading agents", "auto_memory_store": False})
    store = ensure("memory_store", "/memory_stores", {
        "name": "trader-state", "description": "Shared state: watchlists, tickets, stops, journal, reports"},
        headers={"Idempotency-Key": "trader-state-v1"})
    # Seed on every run, never overwriting: the risk gate approves nothing without this file.
    write_memory(client, store, KILL_SWITCH_PATH, json.dumps(KILL_SWITCH_OFF), overwrite=False)

    for folder in sorted((ROOT / "skills").iterdir()):
        archive = package_skill(folder)
        body, content_type = multipart(archive)
        key = f"skill:{folder.name}"
        path = f"/skills/{ids[key]}/versions" if key in ids else "/skills"
        result = client.send(path, body, content_type, shown={"files": archive.name})
        ids.setdefault(key, result["id"])
        # Pin the uploaded version so a later upload cannot change a running agent's rules.
        ids[f"{key}:version"] = result.get("latest_version") or result.get("version") or ids.get(f"{key}:version")
        values[f"SKILL_ID_{env_name(folder.name)}"] = ids[key]
        values[f"SKILL_VERSION_{env_name(folder.name)}"] = ids[f"{key}:version"]
        if not args.dry_run:
            IDS_FILE.write_text(json.dumps(ids, indent=2) + "\n")

    for folder in TEMPLATE_ORDER:
        template = json.loads((ROOT / "agents" / folder / "template.json").read_text())
        for skill in template["skills"]:
            if values.get(skill["version"][2:-1]) is None:
                del skill["version"]
        body = fill(template, values)
        unfilled = [text for text in json.dumps({**body, "system": ""}).split('"') if "${" in text]
        if unfilled:
            sys.exit(f"{folder}: unfilled placeholders {unfilled}")
        shown = fill(template, values | {"QODER_PAT": "***"}) | {"system": "<system-prompt.md>"}
        if len(shown["tools"]) > 1:
            shown["tools"][1]["configs"] = [c for c in shown["tools"][1]["configs"] if c["permission_policy"]["type"] == "always_allow"]
        template_id = ensure(f"template:{folder}", "/templates", body, shown=shown)
        values[f"TMPL_{env_name(folder)}"] = template_id
        # Mounting again is a no-op on Qoder, so do it every run in case an earlier run stopped half way.
        client.send(f"/identities/{identity}/templates/{template_id}/memory_stores",
                    {"memory_store_id": store, "access": "read_write"})

    for schedule in json.loads((ROOT / "schedules" / "schedules.json").read_text()):
        ensure(f"schedule:{schedule['name']}", "/schedules", {
            "identity_id": identity,
            "template_id": values[f"TMPL_{env_name(schedule['template'])}"],
            "environment_id": values["QODER_ENV_ID"],
            "name": schedule["name"],
            "initial_events": [{"type": "user.message", "content": schedule["message"]}],
            "trigger_policy": {"type": "cron", "expression": schedule["cron"], "timezone": "America/New_York"},
            "execution": {"session_mode": "new_session", "max_concurrent_runs": 1, "max_attempts": 1,
                          "timeout_ms": schedule["timeout_ms"]},
        })
    print("done" if not args.dry_run else "dry run complete, nothing was sent")


def package(_args):
    for folder in sorted((ROOT / "skills").iterdir()):
        print(f"wrote {package_skill(folder).relative_to(ROOT)}")


def kill_switch(args):
    client = Client(settings()["QODER_PAT"])
    state = KILL_SWITCH_OFF if args.state == "off" else {
        "active": True, "reason": args.reason, "set_by": "human",
        "set_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    write_memory(client, load_ids()["memory_store"], KILL_SWITCH_PATH, json.dumps(state))
    print(f"kill switch {args.state}")


def run_now(args):
    """Start one run of a schedule immediately, outside its cron slot."""
    schedule_id = load_ids().get(f"schedule:{args.schedule}")
    if not schedule_id:
        names = sorted(key.split(":", 1)[1] for key in load_ids() if key.startswith("schedule:"))
        sys.exit(f"unknown schedule {args.schedule}; choose one of: {', '.join(names)}")
    run = Client(settings()["QODER_PAT"]).send(f"/schedules/{schedule_id}/run", {})
    print(f"started {args.schedule}: {run['id']} ({run['status']})")


def export(args):
    client = Client(settings()["QODER_PAT"])
    store = load_ids()["memory_store"]
    for memory in memories(client, store):
        target = (pathlib.Path(args.out) / memory["path"]).resolve()
        if pathlib.Path(args.out).resolve() not in target.parents:
            sys.exit(f"refusing to write outside {args.out}: {memory['path']}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(client.get(f"/memory_stores/{store}/memories/{memory['id']}")["content"])
        print(f"wrote {target}")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("package").set_defaults(run=package)
    apply_parser = commands.add_parser("apply")
    apply_parser.add_argument("--dry-run", action="store_true")
    apply_parser.set_defaults(run=apply)
    switch_parser = commands.add_parser("kill-switch")
    switch_parser.add_argument("state", choices=["on", "off"])
    switch_parser.add_argument("--reason", default="manual stop")
    switch_parser.set_defaults(run=kill_switch)
    run_parser = commands.add_parser("run")
    run_parser.add_argument("schedule", help="schedule name, e.g. trader-scout")
    run_parser.set_defaults(run=run_now)
    export_parser = commands.add_parser("export")
    export_parser.add_argument("--out", required=True)
    export_parser.set_defaults(run=export)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
