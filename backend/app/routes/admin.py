from datetime import datetime

from flask import Blueprint, jsonify, request, session
from psycopg.errors import UniqueViolation
from psycopg.rows import dict_row

from ..db import get_connection

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def ok(data=None, status=200):
    return jsonify(success=True, data=data), status


def error(message, status=400, code="INVALID_INPUT"):
    return jsonify(success=False, error={"code": code, "message": message}), status


@admin_bp.before_request
def admins_only():
    """Runs before every admin request."""
    if "user_id" not in session:
        return error("Please sign in as an admin.", 401, "NOT_SIGNED_IN")
    with get_connection() as connection:
        user = connection.execute(
            "SELECT role FROM users WHERE user_id = %s AND is_active", (session["user_id"],)
        ).fetchone()
    if not user or user[0] != "admin":
        return error("Admins only.", 403, "FORBIDDEN")
    if request.method != "GET" and not request.is_json:
        return error("Send a JSON request.")


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def text(data, name, limit):
    value = data.get(name)
    value = value.strip() if isinstance(value, str) else ""
    return value if 0 < len(value) <= limit else ""


def rows(sql):
    with get_connection() as connection:
        return connection.cursor(row_factory=dict_row).execute(sql).fetchall()


@admin_bp.get("/buses")
def list_buses():
    return ok(rows("SELECT bus_id, registration_number, operator_name, bus_name, "
                   "seat_capacity, is_active FROM buses ORDER BY bus_id"))


@admin_bp.post("/buses")
def add_bus():
    data = body()
    number = text(data, "number", 30).upper()
    operator, name = text(data, "operator", 120), text(data, "name", 100)
    seats = str(data.get("seats", ""))
    if not (number and operator and name and seats.isdecimal() and 1 <= int(seats) <= 60):
        return error("Fill every field. Seats must be 1 to 60.")
    try:
        with get_connection() as connection:
            bus_id = connection.execute(
                "INSERT INTO buses (operator_name, registration_number, bus_name, seat_capacity) "
                "VALUES (%s, %s, %s, %s) RETURNING bus_id",
                (operator, number, name, int(seats)),
            ).fetchone()[0]
            connection.execute(
                "INSERT INTO seats (bus_id, seat_number) "
                "SELECT %s, n::text FROM generate_series(1, %s) AS n",
                (bus_id, int(seats)),
            )
    except UniqueViolation:
        return error("That bus number already exists.", 409)
    return ok(status=201)


@admin_bp.get("/routes")
def list_routes():
    return ok(rows("SELECT route_id, origin, destination, is_active FROM routes ORDER BY route_id"))


@admin_bp.post("/routes")
def add_route():
    data = body()
    origin, destination = text(data, "origin", 100), text(data, "destination", 100)
    if not origin or not destination or origin.lower() == destination.lower():
        return error("Enter two different cities.")
    with get_connection() as connection:
        exists = connection.execute(
            "SELECT 1 FROM routes WHERE LOWER(origin) = LOWER(%s) AND LOWER(destination) = LOWER(%s)",
            (origin, destination),
        ).fetchone()
        if exists:
            return error("That route already exists.", 409)
        connection.execute(
            "INSERT INTO routes (origin, destination) VALUES (%s, %s)", (origin, destination)
        )
    return ok(status=201)


@admin_bp.post("/<any(buses, routes):kind>/<int:item_id>/toggle")
def toggle(kind, item_id):
    column = "bus_id" if kind == "buses" else "route_id"  # both names come from the fixed URL list
    with get_connection() as connection:
        connection.execute(
            f"UPDATE {kind} SET is_active = NOT is_active WHERE {column} = %s", (item_id,)
        )
    return ok()


@admin_bp.get("/schedules")
def list_schedules():
    items = rows(
        "SELECT s.schedule_id, b.registration_number, r.origin, r.destination, "
        "s.departure_at, s.arrival_at, s.fare, s.status FROM schedules s "
        "JOIN buses b ON b.bus_id = s.bus_id JOIN routes r ON r.route_id = s.route_id "
        "WHERE s.departure_at > NOW() ORDER BY s.departure_at LIMIT 100"
    )
    for item in items:
        item["departure_at"] = item["departure_at"].isoformat()
        item["arrival_at"] = item["arrival_at"].isoformat()
        item["fare"] = float(item["fare"])
    return ok(items)


@admin_bp.post("/schedules")
def add_schedule():
    data = body()
    try:
        bus_id, route_id = int(data["bus_id"]), int(data["route_id"])
        departs = datetime.fromisoformat(data["departure"])
        arrives = datetime.fromisoformat(data["arrival"])
        fare = int(data["fare"])
        valid = departs.tzinfo is None and arrives.tzinfo is None and arrives > departs
    except (KeyError, TypeError, ValueError):
        valid = False
    if not valid or not 0 < fare <= 1_000_000:
        return error("Check the times and fare. Arrival must be after departure.")

    with get_connection() as connection:
        # Lock the bus row so two admins cannot create overlapping trips
        bus = connection.execute(
            "SELECT 1 FROM buses WHERE bus_id = %s AND is_active FOR UPDATE", (bus_id,)
        ).fetchone()
        route = connection.execute(
            "SELECT 1 FROM routes WHERE route_id = %s AND is_active", (route_id,)
        ).fetchone()
        if not bus or not route:
            return error("Choose an active bus and route.")
        # Times typed by the admin are Pakistan time
        times = connection.execute(
            "SELECT %s::timestamp AT TIME ZONE 'Asia/Karachi', "
            "       %s::timestamp AT TIME ZONE 'Asia/Karachi'", (departs, arrives)
        ).fetchone()
        clash = connection.execute(
            "SELECT 1 FROM schedules WHERE bus_id = %s AND status = 'scheduled' "
            "AND departure_at < %s AND arrival_at > %s", (bus_id, times[1], times[0])
        ).fetchone()
        if clash:
            return error("That bus already has a trip at this time.", 409)
        connection.execute(
            "INSERT INTO schedules (bus_id, route_id, departure_at, arrival_at, fare) "
            "VALUES (%s, %s, %s, %s, %s)", (bus_id, route_id, *times, fare)
        )
    return ok(status=201)


@admin_bp.post("/schedules/<int:schedule_id>/cancel")
def cancel_schedule(schedule_id):
    with get_connection() as connection:
        changed = connection.execute(
            "UPDATE schedules SET status = 'cancelled' "
            "WHERE schedule_id = %s AND status = 'scheduled' AND departure_at > NOW() "
            "RETURNING schedule_id", (schedule_id,)
        ).fetchone()
        if not changed:
            return error("This trip cannot be cancelled.", 409)
        connection.execute(
            "UPDATE bookings SET status = 'cancelled', cancelled_at = NOW() "
            "WHERE schedule_id = %s AND status = 'confirmed'", (schedule_id,)
        )
        connection.execute(
            "DELETE FROM active_seat_reservations WHERE schedule_id = %s", (schedule_id,)
        )
    return ok()


@admin_bp.get("/reports/summary")
def report():
    counts = rows("SELECT (SELECT COUNT(*) FROM buses) AS buses, "
                  "(SELECT COUNT(*) FROM routes) AS routes, "
                  "(SELECT COUNT(*) FROM bookings WHERE status = 'confirmed') AS confirmed")[0]
    by_route = rows(
        "SELECT r.origin, r.destination, COUNT(bk.booking_id) AS bookings, "
        "COUNT(bk.booking_id) FILTER (WHERE bk.status = 'cancelled') AS cancelled, "
        "COALESCE(SUM(bk.total_amount) FILTER (WHERE bk.status = 'confirmed'), 0) AS revenue "
        "FROM routes r LEFT JOIN schedules s ON s.route_id = r.route_id "
        "LEFT JOIN bookings bk ON bk.schedule_id = s.schedule_id "
        "GROUP BY r.route_id ORDER BY r.route_id"
    )
    for item in by_route:
        item["revenue"] = float(item["revenue"])
    return ok({"counts": counts, "routes": by_route})
