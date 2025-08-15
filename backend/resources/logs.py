from flask.views import MethodView
from flask_smorest import Blueprint
from ..storage import STORE
from ..schemas import LogsQuery, LogsList

blp = Blueprint("logs", __name__, url_prefix="/logs", description="Logi")

@blp.route("")
class Logs(MethodView):
    @blp.arguments(LogsQuery, location="query")
    @blp.response(200, LogsList)
    def get(self, args):
        limit = max(1, min(200, int(args.get("limit", 50))))
        return {"items": STORE.logs[:limit]}