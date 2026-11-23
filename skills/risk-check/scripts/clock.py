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


def hold_until(calendar_path, date):
    """The next session's date when the day after `date` is a market holiday in the calendar, else None.

    That is the one session whose close the SPY holiday leg holds through.
    """
    calendar = json.loads(pathlib.Path(calendar_path).read_text())
    next_day = (datetime.date.fromisoformat(date) + datetime.timedelta(days=1)).isoformat()
    if date not in calendar["sessions"] or next_day not in calendar["closed"]:
        return None
    later = sorted(session for session in calendar["sessions"] if session > date)
    return later[0] if later else None
