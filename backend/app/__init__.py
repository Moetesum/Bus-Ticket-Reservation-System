import os
from pathlib import Path

from flask import Flask

from .guard import guard, no_cache
from .routes.admin import admin_bp
from .routes.auth import auth_bp
from .routes.bookings import bookings_bp
from .routes.schedules import schedules_bp

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def create_app():
    # Flask serves the frontend too, so no CORS setup is needed
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    secret = os.getenv("SECRET_KEY")  # loaded from .env by db.py
    if not secret:
        raise RuntimeError("SECRET_KEY is missing from .env")
    app.config.update(SECRET_KEY=secret, SESSION_COOKIE_SAMESITE="Lax")

    app.before_request(guard)
    app.after_request(no_cache)
    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(schedules_bp)

    @app.get("/")
    def home():
        return app.send_static_file("index.html")

    return app
