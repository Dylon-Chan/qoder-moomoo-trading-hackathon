"""US Eastern time and the session calendar. Never trust the container's local clock."""
import datetime
import json
import pathlib
import zoneinfo

NEW_YORK = zoneinfo.ZoneInfo("America/New_York")


def now_et(override=None):
    """(date, "HH:MM") in US Eastern. `override` is an ISO timestamp already in Eastern time."""
    moment = datetime.datetime.fromisoformat(override) if override else datetime.datetime.now(NEW_YORK)
    return moment.date().isoformat(), moment.strftime("%H:%M")


def session_kind(calendar_path, date):
    """"full", "half" or "closed" for a date, from config/calendar.json."""
    calendar = json.loads(pathlib.Path(calendar_path).read_text())
    if date not in calendar["sessions"]:
        return "closed"
    return "half" if date in calendar["half_days"] else "full"
