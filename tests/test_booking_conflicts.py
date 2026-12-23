import pytest
from booking_service import has_overlap, parse_iso_slot


def test_rejects_overlapping_slot():
    existing = [
        {
            "charger_id": "CHG-01",
            "start_time": "2026-12-23T10:00:00",
            "end_time": "2026-12-23T11:30:00",
            "status": "confirmed",
        }
    ]
    start, end = parse_iso_slot("2026-12-23T11:00:00", "2026-12-23T12:00:00")
    assert has_overlap(start, end, existing) is True


def test_allows_adjacent_and_cancelled_slots():
    existing = [
        {
            "charger_id": "CHG-01",
            "start_time": "2026-12-23T10:00:00",
            "end_time": "2026-12-23T11:00:00",
            "status": "confirmed",
        },
        {
            "charger_id": "CHG-01",
            "start_time": "2026-12-23T11:00:00",
            "end_time": "2026-12-23T12:00:00",
            "status": "cancelled",
        },
    ]
    start, end = parse_iso_slot("2026-12-23T11:00:00", "2026-12-23T12:00:00")
    assert has_overlap(start, end, existing) is False


def test_invalid_time_range_raises():
    with pytest.raises(ValueError):
        parse_iso_slot("2026-12-23T12:00:00", "2026-12-23T12:00:00")
