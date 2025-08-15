from flask.views import MethodView
from flask_smorest import Blueprint
from ..storage import STORE
from ..schemas import ConfigSchema

blp = Blueprint("config", __name__, url_prefix="/config", description="Konfiguracja")

@blp.route("")
class Config(MethodView):
    @blp.response(200, ConfigSchema)
    def get(self):
        return {
            "speedLimit": STORE.speed_limit,
            "obstacleStopDistance": STORE.obstacle_stop_distance,
        }

    @blp.arguments(ConfigSchema, location="json")
    @blp.response(200)
    def patch(self, data):
        if "speedLimit" in data:
            v = float(data["speedLimit"])
            STORE.speed_limit = max(0.0, min(1.0, v))
        if "obstacleStopDistance" in data:
            d = float(data["obstacleStopDistance"])
            STORE.obstacle_stop_distance = max(0.1, min(2.0, d))
        return {"ok": True, **data}