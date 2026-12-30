from pathlib import Path

from flask import Flask

from .routes.schedules import schedules_bp

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def create_app():
    # Flask serves the frontend too, so no CORS setup is needed
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    app.register_blueprint(schedules_bp)

    @app.get("/")
    def home():
        return app.send_static_file("index.html")

    return app
