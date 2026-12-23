from datetime import datetime
from typing import Any, Dict, List


class BookingConflictError(Exception):
    """Raised when a requested slot overlaps an existing booking."""


def parse_iso_slot(start_iso: str, end_iso: str) -> tuple[datetime, datetime]:
    start = datetime.fromisoformat(start_iso)
    end = datetime.fromisoformat(end_iso)
    if end <= start:
        raise ValueError("end_time must be after start_time")
    return start, end


def has_overlap(
    new_start: datetime,
    new_end: datetime,
    existing_bookings: List[Dict[str, Any]],
) -> bool:
    for booking in existing_bookings:
        if booking.get("status") in {"cancelled", "rejected"}:
            continue
        existing_start = datetime.fromisoformat(booking["start_time"])
        existing_end = datetime.fromisoformat(booking["end_time"])
        if new_start < existing_end and new_end > existing_start:
            return True
    return False


def create_slot_booking(
    db: Any,
    collection_name: str,
    payload: Dict[str, str],
) -> Dict[str, Any]:
    charger_id = payload["charger_id"].strip()
    user_id = payload["user_id"].strip()
    start_dt, end_dt = parse_iso_slot(payload["start_time"], payload["end_time"])

    existing_docs = (
        db.collection(collection_name)
        .where("charger_id", "==", charger_id)
        .stream()
    )
    existing_bookings = [doc.to_dict() for doc in existing_docs]

    if has_overlap(start_dt, end_dt, existing_bookings):
        raise BookingConflictError("Selected time slot overlaps an existing booking.")

    record = {
        "charger_id": charger_id,
        "user_id": user_id,
        "start_time": start_dt.isoformat(),
        "end_time": end_dt.isoformat(),
        "status": "confirmed",
    }
    doc_ref = db.collection(collection_name).document()
    doc_ref.set(record)
    return {"id": doc_ref.id, **record}
