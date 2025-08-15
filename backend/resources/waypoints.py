from flask.views import MethodView
from flask_smorest import Blueprint, abort
import uuid
from ..storage import STORE, Waypoint
from ..schemas import WaypointSchema, WaypointListSchema

blp = Blueprint("waypoints", __name__, url_prefix="/waypoints", description="Punkty trasy")

@blp.route("")
class Waypoints(MethodView):
    @blp.response(200, WaypointListSchema)
    def get(self):
        return {"items": [w.__dict__ for w in STORE.waypoints]}

    @blp.arguments(WaypointSchema, location="json")
    @blp.response(200)
    def post(self, data):
        w = Waypoint(id=str(uuid.uuid4()), name=data["name"], x=float(data["x"]), y=float(data["y"]))
        STORE.waypoints.append(w)
        return {"item": w.__dict__}

@blp.route("/<string:wp_id>")
class WaypointItem(MethodView):
    @blp.response(200)
    def delete(self, wp_id):
        before = len(STORE.waypoints)
        STORE.waypoints = [w for w in STORE.waypoints if w.id != wp_id]
        if len(STORE.waypoints) == before:
            abort(404, message="Waypoint not found")
        return {"ok": True}