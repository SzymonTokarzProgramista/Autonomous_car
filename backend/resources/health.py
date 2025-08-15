from flask.views import MethodView
from flask_smorest import Blueprint
import time

blp = Blueprint("health", __name__, url_prefix="/health", description="Healthcheck")

@blp.route("")
class Health(MethodView):
    @blp.response(200)
    def get(self):
        return {"status": "ok", "now": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}