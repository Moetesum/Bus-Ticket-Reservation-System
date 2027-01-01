"""Every page and API needs a signed-in user with the right role."""
import posixpath

from flask import jsonify, redirect, request, session

from .db import get_connection

PUBLIC_PAGES = {"/login.html", "/register.html", "/favicon.ico"}
PUBLIC_PREFIXES = ("/css/", "/js/", "/api/auth/")
HOME = {"admin": "/admin/dashboard.html", "user": "/index.html"}


def current_role():
    if "user_id" not in session:
        return None
    with get_connection() as connection:
        row = connection.execute(
            "SELECT role FROM users WHERE user_id = %s AND is_active", (session["user_id"],)
        ).fetchone()
    return None if not row else "admin" if row[0] == "admin" else "user"


def deny(status, message, target):
    if request.path.startswith("/api/"):
        code = "NOT_SIGNED_IN" if status == 401 else "FORBIDDEN"
        return jsonify(success=False, error={"code": code, "message": message}), status
    return redirect(target)


def guard():
    # Normalise first, so /js/../admin/ cannot pass as a public path
    path = "/" + posixpath.normpath(request.path).lstrip("/")
    if path.startswith(PUBLIC_PREFIXES):
        return None
    role = current_role()
    if path in PUBLIC_PAGES:
        return redirect(HOME[role]) if role and path.endswith(".html") else None
    if not role:
        return deny(401, "Please sign in.", "/login.html")
    wants_admin = path in ("/admin", "/api/admin") or path.startswith(("/admin/", "/api/admin/"))
    if wants_admin != (role == "admin"):
        return deny(403, "Your account cannot open this.", HOME[role])
    return None


def no_cache(response):
    # Stops the Back button showing private pages after sign out
    if not request.path.startswith(("/css/", "/js/")):
        response.headers["Cache-Control"] = "no-store"
    return response
