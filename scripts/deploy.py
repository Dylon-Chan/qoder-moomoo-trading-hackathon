"""Create or update the Qoder Cloud Agents resources for this project.

    python scripts/deploy.py package            # zip each skill into dist/
    python scripts/deploy.py apply --dry-run    # print every request, send nothing
    python scripts/deploy.py apply              # environment, identity, skills, templates, schedules

Reads QODER_PAT, REPO_URL, REPO_READ_TOKEN, STATE_REPO_URL, STATE_REPO_TOKEN and
MOOMOO_VAULT_ID from the environment or .env.
Created ids are kept in .qoder-ids.json so a second run updates instead of duplicating.
Not yet run against the live API: check the first real run step by step.
"""
import argparse
import json
import os
import pathlib
import sys
import urllib.request
import uuid
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.qoder.com/api/v1/forward"
IDS_FILE = ROOT / ".qoder-ids.json"
SECRETS = ("QODER_PAT", "REPO_READ_TOKEN", "STATE_REPO_TOKEN")
SETTINGS = ("QODER_PAT", "REPO_URL", "REPO_READ_TOKEN", "STATE_REPO_URL", "STATE_REPO_TOKEN", "MOOMOO_VAULT_ID")
TEMPLATE_ORDER = ["analyst", "strategist", "risk-manager", "executor", "orchestrator", "watchdog", "reporter"]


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


class Client:
    def __init__(self, token, dry_run):
        self.token, self.dry_run = token, dry_run

    def send(self, path, body=None, content_type="application/json", shown=None):
        data = json.dumps(body).encode() if content_type == "application/json" else body
        if self.dry_run:
            print(f"POST {API}{path}\n{json.dumps(shown if shown is not None else body, indent=2)[:1500]}\n")
            return {"id": f"dry-run-{path.strip('/').replace('/', '-')}"}
        request = urllib.request.Request(API + path, data=data, method="POST", headers={
            "Authorization": f"Bearer {self.token}", "Content-Type": content_type})
        with urllib.request.urlopen(request) as response:
            return json.loads(response.read())


def package_skill(folder):
    out = ROOT / "dist" / f"{folder.name}.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.write(path, pathlib.Path(folder.name) / path.relative_to(folder))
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


def masked(values):
    return {key: ("***" if key in SECRETS else value) for key, value in values.items()}


def apply(args):
    env = load_env()
    missing = [key for key in SETTINGS if not env.get(key)]
    if missing and not args.dry_run:
        sys.exit(f"missing settings: {', '.join(missing)}")
    values = {key: env.get(key) or f"<{key}>" for key in SETTINGS}
    ids = json.loads(IDS_FILE.read_text()) if IDS_FILE.exists() else {}
    client = Client(values["QODER_PAT"], args.dry_run)

    def ensure(key, path, body, **kwargs):
        existing = ids.get(key)
        result = client.send(f"{path}/{existing}" if existing else path, body, **kwargs)
        ids[key] = existing or result["id"]
        if not args.dry_run:
            IDS_FILE.write_text(json.dumps(ids, indent=2) + "\n")
        return ids[key]

    values["QODER_ENV_ID"] = ensure("environment", "/environments", {
        "name": "trader-env", "description": "Paper-trading agents", "config": {"type": "cloud", "packages": {"pip": ["tzdata"]}}})
    values["QODER_IDENTITY_ID"] = ensure("identity", "/identities", {
        "external_id": "moomoo-qoder-challenge", "name": "Trading agents"})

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
        shown = fill(template, masked(values)) | {"system": "<system-prompt.md>"}
        if len(shown["tools"]) > 1:
            shown["tools"][1]["configs"] = [c for c in shown["tools"][1]["configs"] if c["permission_policy"]["type"] == "always_allow"]
        values[f"TMPL_{env_name(folder)}"] = ensure(f"template:{folder}", "/templates", body, shown=shown)

    for schedule in json.loads((ROOT / "schedules" / "schedules.json").read_text()):
        ensure(f"schedule:{schedule['name']}", "/schedules", {
            "identity_id": values["QODER_IDENTITY_ID"],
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


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("package").set_defaults(run=package)
    apply_parser = commands.add_parser("apply")
    apply_parser.add_argument("--dry-run", action="store_true")
    apply_parser.set_defaults(run=apply)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
