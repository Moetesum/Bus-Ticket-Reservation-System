from flask import Blueprint, jsonify, request, session
from psycopg.errors import UniqueViolation
from werkzeug.security import check_password_hash, generate_password_hash

from ..db import get_connection

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def error(code, message, status):
    return jsonify(success=False, error={"code": code, "message": message}), status


def read_fields(*names):
    body = request.get_json(silent=True)
    body = body if isinstance(body, dict) else {}
    return [body[n] if isinstance(body.get(n), str) else "" for n in names]


def sign_in(user_id, name, role):
    session.clear()
    session["user_id"] = user_id
    return jsonify(success=True, data={"full_name": name, "role": role})


@auth_bp.post("/register")
def register():
    name, email, password = read_fields("name", "email", "password")
    name, email = name.strip(), email.strip().lower()

    if not name or len(name) > 120 or "@" not in email or len(email) > 254:
        return error("INVALID_INPUT", "Enter a valid name and email.", 400)
    if len(password) < 8:
        return error("WEAK_PASSWORD", "Password needs at least 8 characters.", 400)

    try:
        with get_connection() as connection:
            user_id, role = connection.execute(
                "INSERT INTO users (full_name, email, password_hash) "
                "VALUES (%s, %s, %s) RETURNING user_id, role",
                (name, email, generate_password_hash(password)),
            ).fetchone()
    except UniqueViolation:
        return error("EMAIL_TAKEN", "That email is already registered.", 409)

    return sign_in(user_id, name, role), 201


@auth_bp.post("/login")
def login():
    email, password = read_fields("email", "password")

    with get_connection() as connection:
        user = connection.execute(
            "SELECT user_id, full_name, role, password_hash FROM users "
            "WHERE LOWER(email) = LOWER(%s) AND is_active",
            (email.strip(),),
        ).fetchone()

    if not user or not check_password_hash(user[3], password):
        return error("BAD_LOGIN", "Wrong email or password.", 401)
    return sign_in(user[0], user[1], user[2])


@auth_bp.post("/logout")
def logout():
    if not request.is_json:
        return error("INVALID_INPUT", "Send a JSON request.", 400)
    session.clear()
    return jsonify(success=True, data=None)


@auth_bp.get("/me")
def me():
    user = None
    if "user_id" in session:
        with get_connection() as connection:
            user = connection.execute(
                "SELECT full_name, role FROM users WHERE user_id = %s AND is_active",
                (session["user_id"],),
            ).fetchone()
    if not user:
        return error("NOT_SIGNED_IN", "Please sign in.", 401)
    return jsonify(success=True, data={"full_name": user[0], "role": user[1]})
