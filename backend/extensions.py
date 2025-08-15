from flask_smorest import Api
from flask_cors import CORS

api = Api()

def init_extensions(app):
    # CORS dla frontu (np. :5173 lub :5500). Na start – otwarty.
    CORS(app, resources={r"/*": {"origins": "*"}})
    api.init_app(app)

    # Konfiguracja OpenAPI
    app.config.update(
        API_TITLE="Autonomiczne autko API",
        API_VERSION="0.1.0",
        OPENAPI_VERSION="3.0.3",
        OPENAPI_URL_PREFIX="/",
        OPENAPI_JSON_PATH="openapi.json",
        OPENAPI_REDOC_PATH="redoc",
        OPENAPI_SWAGGER_UI_PATH="docs",
    )