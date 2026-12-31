import secrets

from flask import Blueprint, jsonify, request, session
from psycopg.errors import UniqueViolation
from psycopg.rows import dict_row

from ..db import get_connection

bookings_bp = Blueprint("bookings", __name__, url_prefix="/api")


def error(code, message, status):
    return jsonify(success=False, error={"code": code, "message": message}), status


# A trip that can still be booked
TRIP_SQL = """
SELECT s.bus_id, s.fare FROM schedules s
  JOIN buses b ON b.bus_id = s.bus_id
  JOIN routes r ON r.route_id = s.route_id
 WHERE s.schedule_id = %s AND s.status = 'scheduled' AND s.departure_at > NOW()
   AND b.is_active AND r.is_active
"""


@bookings_bp.get("/schedules/<int:schedule_id>/seats")
def seat_map(schedule_id):
    with get_connection() as connection:
        cursor = connection.cursor(row_factory=dict_row)
        trip = cursor.execute(TRIP_SQL, (schedule_id,)).fetchone()
        if not trip:
            return error("TRIP_NOT_FOUND", "This trip is not available.", 404)
        seats = cursor.execute(
            "SELECT st.seat_number, a.reservation_id IS NOT NULL AS taken "
            "FROM seats st LEFT JOIN active_seat_reservations a "
            "  ON a.seat_id = st.seat_id AND a.schedule_id = %s "
            "WHERE st.bus_id = %s AND st.is_active "
            "ORDER BY LENGTH(st.seat_number), st.seat_number",
            (schedule_id, trip["bus_id"]),
        ).fetchall()
    return jsonify(success=True, data={"fare": float(trip["fare"]), "seats": seats})


@bookings_bp.post("/bookings")
def create_booking():
    if "user_id" not in session:
        return error("NOT_SIGNED_IN", "Please sign in to book.", 401)

    body = request.get_json(silent=True)
    body = body if isinstance(body, dict) else {}
    schedule_id, numbers = body.get("schedule_id"), body.get("seats")
    if (
        type(schedule_id) is not int
        or not isinstance(numbers, list)
        or not 0 < len(numbers) <= 32
        or not all(isinstance(n, str) for n in numbers)
        or len(set(numbers)) != len(numbers)
    ):
        return error("INVALID_INPUT", "Choose a trip and your seats.", 400)

    reference = "BTR-" + secrets.token_hex(6).upper()
    try:
        # One transaction: everything is saved, or nothing is
        with get_connection() as connection:
            trip = connection.execute(TRIP_SQL, (schedule_id,)).fetchone()
            if not trip:
                return error("TRIP_NOT_FOUND", "This trip is not available.", 404)
            bus_id, fare = trip

            # Only seats that belong to this trip's bus are accepted
            seat_ids = [row[0] for row in connection.execute(
                "SELECT seat_id FROM seats "
                "WHERE bus_id = %s AND is_active AND seat_number = ANY(%s) "
                "ORDER BY seat_id",
                (bus_id, numbers),
            ).fetchall()]
            if len(seat_ids) != len(numbers):
                return error("INVALID_SEAT", "A selected seat does not exist.", 400)

            total = fare * len(seat_ids)
            booking_id = connection.execute(
                "INSERT INTO bookings (booking_reference, user_id, schedule_id, total_amount) "
                "VALUES (%s, %s, %s, %s) RETURNING booking_id",
                (reference, session["user_id"], schedule_id, total),
            ).fetchone()[0]

            for seat_id in seat_ids:
                # UNIQUE (schedule_id, seat_id) stops two people getting the same seat
                connection.execute(
                    "INSERT INTO active_seat_reservations (schedule_id, seat_id, booking_id) "
                    "VALUES (%s, %s, %s)",
                    (schedule_id, seat_id, booking_id),
                )
                connection.execute(
                    "INSERT INTO booking_seats (booking_id, schedule_id, seat_id, fare_at_booking) "
                    "VALUES (%s, %s, %s, %s)",
                    (booking_id, schedule_id, seat_id, fare),
                )
    except UniqueViolation:
        return error("SEAT_UNAVAILABLE", "One or more seats were just taken.", 409)

    return jsonify(success=True, data={"booking_reference": reference, "total": float(total)}), 201


@bookings_bp.get("/bookings/me")
def my_bookings():
    if "user_id" not in session:
        return error("NOT_SIGNED_IN", "Please sign in to see your bookings.", 401)

    with get_connection() as connection:
        rows = connection.cursor(row_factory=dict_row).execute(
            "SELECT bk.booking_id, bk.booking_reference, bk.status, bk.total_amount, "
            "       r.origin, r.destination, s.departure_at, "
            "       array_agg(st.seat_number ORDER BY st.seat_id) AS seats "
            "FROM bookings bk "
            "JOIN schedules s ON s.schedule_id = bk.schedule_id "
            "JOIN routes r ON r.route_id = s.route_id "
            "JOIN booking_seats bs ON bs.booking_id = bk.booking_id "
            "JOIN seats st ON st.seat_id = bs.seat_id "
            "WHERE bk.user_id = %s "
            "GROUP BY bk.booking_id, r.route_id, s.schedule_id "
            "ORDER BY bk.booked_at DESC",
            (session["user_id"],),
        ).fetchall()

    for row in rows:
        row["total_amount"] = float(row["total_amount"])
        row["departure_at"] = row["departure_at"].isoformat()
    return jsonify(success=True, data=rows)


@bookings_bp.post("/bookings/<int:booking_id>/cancel")
def cancel_booking(booking_id):
    if "user_id" not in session:
        return error("NOT_SIGNED_IN", "Please sign in.", 401)
    if not request.is_json:
        return error("INVALID_INPUT", "Send a JSON request.", 400)

    with get_connection() as connection:
        cancelled = connection.execute(
            "UPDATE bookings bk SET status = 'cancelled', cancelled_at = NOW() "
            "FROM schedules s "
            "WHERE s.schedule_id = bk.schedule_id AND bk.booking_id = %s "
            "  AND bk.user_id = %s AND bk.status = 'confirmed' AND s.departure_at > NOW() "
            "RETURNING bk.booking_id",
            (booking_id, session["user_id"]),
        ).fetchone()
        if not cancelled:
            return error("CANNOT_CANCEL", "This booking cannot be cancelled.", 409)
        connection.execute(
            "DELETE FROM active_seat_reservations WHERE booking_id = %s", (booking_id,)
        )
    return jsonify(success=True, data=None)
