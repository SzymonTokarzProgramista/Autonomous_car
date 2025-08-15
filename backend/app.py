from __future__ import annotations
import os
from flask import Flask
from dotenv import load_dotenv
from extensions import init_extensions, api
from resources.health import blp as health_blp
from resources.drive import blp as drive_blp
from resources.config import blp as config_blp
from resources.waypoints import blp as waypoints_blp
from resources.sensors import blp as sensors_blp
from resources.logs import blp as logs_blp

load_dotenv()

def create_app():
    app = Flask(__name__)
    init_extensions(app)

    # Rejestracja blueprintów
    api.register_blueprint(health_blp)
    api.register_blueprint(drive_blp)
    api.register_blueprint(config_blp)
    api.register_blueprint(waypoints_blp)
    api.register_blueprint(sensors_blp)
    api.register_blueprint(logs_blp)

    return app

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    host = os.getenv("HOST", "127.0.0.1")
    app = create_app()
    app.run(host=host, port=port, debug=bool(int(os.getenv("FLASK_DEBUG", "1"))))