from datetime import date

from flask import Blueprint, jsonify, request
from psycopg.rows import dict_row

from ..db import get_connection

schedules_bp = Blueprint("schedules", __name__)

SEARCH_SQL = """
SELECT s.schedule_id, b.operator_name, b.bus_name,
       r.origin, r.destination, s.departure_at, s.arrival_at, s.fare,
       (SELECT COUNT(*) FROM seats st
         WHERE st.bus_id = b.bus_id AND st.is_active)
     - (SELECT COUNT(*) FROM active_seat_reservations a
         WHERE a.schedule_id = s.schedule_id) AS available_seats
  FROM schedules s
  JOIN buses b ON b.bus_id = s.bus_id
  JOIN routes r ON r.route_id = s.route_id
 WHERE LOWER(r.origin) = LOWER(%s)
   AND LOWER(r.destination) = LOWER(%s)
   AND (s.departure_at AT TIME ZONE 'Asia/Karachi')::date = %s
   AND s.departure_at > NOW()
   AND s.status = 'scheduled' AND b.is_active AND r.is_active
 ORDER BY s.departure_at
"""


def error(code, message, status):
    return jsonify(success=False, error={"code": code, "message": message}), status


@schedules_bp.get("/api/schedules")
def search_schedules():
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()

    if not origin or not destination or origin.lower() == destination.lower():
        return error("INVALID_ROUTE", "Enter two different cities.", 400)
    try:
        travel_date = date.fromisoformat(request.args.get("date", ""))
    except ValueError:
        return error("INVALID_DATE", "Enter a valid travel date.", 400)

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(SEARCH_SQL, (origin, destination, travel_date))
            trips = cursor.fetchall()

    for trip in trips:
        trip["departure_at"] = trip["departure_at"].isoformat()
        trip["arrival_at"] = trip["arrival_at"].isoformat()
        trip["fare"] = float(trip["fare"])

    return jsonify(success=True, data=trips)
