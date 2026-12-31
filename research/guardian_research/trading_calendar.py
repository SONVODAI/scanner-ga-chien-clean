"""HOSE/HNX trading sessions for Guardian Research T+.

The calendar is independent of canonical-bar coverage. A missing session
file does not remove that date from T+n. Weekends and published exchange
holidays stay off the calendar. Makeup Saturdays are not trading days.
"""

from __future__ import annotations

from datetime import date, timedelta

# Official HOSE/HNX closures covering the Guardian Research window and
# the published 2026-2027 notices. 2026-11-24 was added after the annual
# 2026 notice. 2026-08-22 was a labour makeup Saturday with no trading.
EXCHANGE_HOLIDAYS = frozenset({
    "2026-01-01",
    "2026-02-16",
    "2026-02-17",
    "2026-02-18",
    "2026-02-19",
    "2026-02-20",
    "2026-04-27",
    "2026-04-30",
    "2026-05-01",
    "2026-08-31",
    "2026-09-01",
    "2026-09-02",
    "2026-11-24",
    "2027-01-01",
    "2027-02-04",
    "2027-02-05",
    "2027-02-08",
    "2027-02-09",
    "2027-02-10",
    "2027-04-16",
    "2027-04-30",
    "2027-05-03",
    "2027-07-27",
    "2027-11-24",
})


def is_trading_session(day: str) -> bool:
    """True when HOSE/HNX hold a cash session on this calendar date."""
    try:
        parsed = date.fromisoformat(str(day)[:10])
    except ValueError:
        return False
    return parsed.weekday() < 5 and parsed.isoformat() not in EXCHANGE_HOLIDAYS


def trading_sessions_between(start: str, end: str) -> list[str]:
    """Inclusive exchange sessions from start through end."""
    first = date.fromisoformat(str(start)[:10])
    last = date.fromisoformat(str(end)[:10])
    if last < first:
        return []
    sessions = []
    cursor = first
    while cursor <= last:
        token = cursor.isoformat()
        if is_trading_session(token):
            sessions.append(token)
        cursor += timedelta(days=1)
    return sessions


def overlay_independent_calendar(store: dict) -> dict:
    """Copy the store and replace T+ sessions with the exchange calendar.

    Prices stay on the original rows. A trading day with no close remains
    on the calendar so T+n cannot slide onto a later session.
    """
    sessions = [str(item) for item in store.get("trading_sessions") or []]
    as_of = str(store.get("as_of") or (sessions[-1] if sessions else ""))
    if not sessions or not as_of:
        return store
    calendar = trading_sessions_between(sessions[0], as_of)
    if not calendar or calendar[-1] != as_of:
        return store
    overlaid = dict(store)
    overlaid["trading_sessions"] = calendar
    return overlaid
