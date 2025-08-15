from flask.views import MethodView
from flask_smorest import Blueprint
import random
from ..storage import STORE
from ..schemas import SensorsSchema

blp = Blueprint("sensors", __name__, url_prefix="/sensors", description="Czujniki")

@blp.route("")
class Sensors(MethodView):
    @blp.response(200, SensorsSchema)
    def get(self):
        ultrasonic = max(0.05, random.uniform(0.1, 1.5) - (STORE.speed * 0.2 if STORE.driving else 0))
        imu = {
            "ax": random.uniform(-0.2, 0.2),
            "ay": random.uniform(-0.2, 0.2),
            "az": 9.81 + random.uniform(-0.1, 0.1),
            "gx": random.uniform(-2, 2),
            "gy": random.uniform(-2, 2),
            "gz": random.uniform(-2, 2),
        }
        camera = {
            "fps": int(random.uniform(12, 25)),
            "objects": ([{"id": "obj1", "type": "obstacle", "distance": ultrasonic}] if (STORE.driving and ultrasonic < STORE.obstacle_stop_distance) else [])
        }
        return {"ultrasonic": ultrasonic, "imu": imu, "camera": camera}