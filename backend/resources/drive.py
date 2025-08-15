from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import ValidationError
from ..storage import STORE
from ..schemas import StatusSchema, StartSchema, SpeedSchema, RouteSchema

blp = Blueprint("drive", __name__, url_prefix="/drive", description="Sterowanie jazdą")

@blp.route("/status")
class Status(MethodView):
    @blp.response(200, StatusSchema)
    def get(self):
        return STORE.status()

@blp.route("/start")
class Start(MethodView):
    @blp.arguments(StartSchema, location="json")
    @blp.response(200)
    def post(self, data):
        mode = data.get("mode")
        if mode and mode not in ("manual","autonomous"):
            abort(400, message="Invalid mode")
        if mode:
            STORE.mode = mode
        STORE.driving = True
        return {"ok": True, "driving": STORE.driving, "mode": STORE.mode}

@blp.route("/stop")
class Stop(MethodView):
    @blp.response(200)
    def post(self):
        STORE.driving = False
        STORE.route_active = False
        return {"ok": True, "driving": STORE.driving}

@blp.route("/set-speed")
class SetSpeed(MethodView):
    @blp.arguments(SpeedSchema, location="json")
    @blp.response(200)
    def post(self, data):
        v = float(data["speed"])
        v = max(0.0, min(1.0, v))
        v = min(v, STORE.speed_limit)
        STORE.speed = v
        return {"ok": True, "speed": STORE.speed}

@blp.route("/route")
class Route(MethodView):
    @blp.arguments(RouteSchema, location="json")
    @blp.response(200)
    def post(self, data):
        ids = data.get("waypointIds", [])
        if not ids:
            abort(400, message="waypointIds required")
        ids_set = {w.id for w in STORE.waypoints}
        missing = [i for i in ids if i not in ids_set]
        if missing:
            abort(404, message=f"Unknown waypoints: {','.join(missing)}")
        STORE.route_active = True
        STORE.driving = True
        STORE.mode = "autonomous"
        return {"ok": True, "routeActive": STORE.route_active}