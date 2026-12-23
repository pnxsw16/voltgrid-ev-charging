import os
from functools import lru_cache
from flask import Blueprint, jsonify, request
import firebase_admin
from firebase_admin import credentials, firestore
from booking_service import BookingConflictError, create_slot_booking

booking_bp = Blueprint("firebase_booking", __name__)


@lru_cache(maxsize=1)
def get_firestore_client():
    cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH", "firebase-service-account.json")
    if not firebase_admin._apps:
        cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(cred)
    return firestore.client()


@booking_bp.post("/api/reservations")
def reserve_slot():
    data = request.get_json(silent=True) or {}
    required = ("charger_id", "user_id", "start_time", "end_time")
    if not all(data.get(field) for field in required):
        return jsonify({"error": "Missing required slot fields."}), 400

    collection_name = os.getenv("FIREBASE_BOOKINGS_COLLECTION", "slot_bookings")
    try:
        booking = create_slot_booking(
            db=get_firestore_client(),
            collection_name=collection_name,
            payload=data,
        )
        return jsonify(booking), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except BookingConflictError as exc:
        return jsonify({"error": str(exc)}), 409
