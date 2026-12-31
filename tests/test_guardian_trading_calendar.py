"""Guardian T+ calendar stays independent of canonical coverage."""

from research.guardian_research.trading_calendar import (
    is_trading_session,
    overlay_independent_calendar,
    trading_sessions_between,
)


def test_weekends_holidays_and_makeup_saturday_are_closed():
    assert is_trading_session("2026-08-28") is True
    assert is_trading_session("2026-08-29") is False
    assert is_trading_session("2026-08-22") is False
    assert is_trading_session("2026-08-31") is False
    assert is_trading_session("2026-09-02") is False
    assert is_trading_session("2026-09-03") is True
    assert is_trading_session("2026-11-24") is False
    assert is_trading_session("2026-12-25") is True
    sessions = trading_sessions_between("2026-08-28", "2026-09-03")
    assert sessions == ["2026-08-28", "2026-09-03"]


def test_overlay_keeps_a_missing_canonical_day_on_the_calendar():
    store = {
        "as_of": "2026-12-28",
        "trading_sessions": [
            "2026-12-18",
            "2026-12-21",
            "2026-12-22",
            "2026-12-23",
            "2026-12-24",
            "2026-12-28",
        ],
        "rows": [],
    }
    overlaid = overlay_independent_calendar(store)
    assert "2026-12-25" in overlaid["trading_sessions"]
    assert overlaid["trading_sessions"][-1] == "2026-12-28"
    assert store["trading_sessions"] == [
        "2026-12-18",
        "2026-12-21",
        "2026-12-22",
        "2026-12-23",
        "2026-12-24",
        "2026-12-28",
    ]
