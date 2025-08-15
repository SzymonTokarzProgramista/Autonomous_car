from __future__ import annotations
import threading
import time
import uuid
from dataclasses import dataclass, asdict
from typing import List, Dict

@dataclass
class Pose:
    x: float = 0.0
    y: float = 0.0
    heading: float = 0.0

@dataclass
class Waypoint:
    id: str
    name: str
    x: float
    y: float

class InMemoryStore:
    def __init__(self):
        self._lock = threading.RLock()
        self.driving = False
        self.mode = "manual"  # manual | autonomous
        self.speed = 0.3       # 0..1
        self.speed_limit = 0.6 # 0..1
        self.battery = 0.86    # 0..1
        self.pose = Pose()
        self.obstacle_stop_distance = 0.35  # m
        self.route_active = False
        self.waypoints: List[Waypoint] = [
            Waypoint(id="w1", name="Start", x=0, y=0),
            Waypoint(id="w2", name="Checkpoint", x=4, y=2),
            Waypoint(id="w3", name="Meta", x=8, y=3),
        ]
        self.logs: List[Dict] = []
        self._push_log("info", "InMemoryStore ready.")
        # Prosty ticker do symulacji – można wyłączyć usuwając wątek
        self._running = True
        self._ticker = threading.Thread(target=self._tick, daemon=True)
        self._ticker.start()

    def _push_log(self, level: str, msg: str):
        with self._lock:
            self.logs.insert(0, {
                "id": str(uuid.uuid4()),
                "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "level": level,
                "msg": msg,
            })
            self.logs[:] = self.logs[:400]

    def status(self) -> Dict:
        with self._lock:
            return {
                "driving": self.driving,
                "mode": self.mode,
                "speed": self.speed,
                "battery": self.battery,
                "pose": asdict(self.pose),
                "routeActive": self.route_active,
                "speedLimit": self.speed_limit,
                "obstacleStopDistance": self.obstacle_stop_distance,
            }

    def _tick(self):
        import math, random
        while self._running:
            with self._lock:
                if self.driving:
                    v = self.speed * 0.15
                    self.pose.x += v * math.cos(self.pose.heading)
                    self.pose.y += v * math.sin(self.pose.heading)
                    self.pose.heading += (random.random() - 0.5) * 0.04
                self.battery = max(0.0, min(1.0, self.battery - (0.0006 if self.driving else 0.0001)))
                fake_obstacle = (random.random() < 0.2)
                dist = random.random() * 0.4 if fake_obstacle else 1.0
                if self.mode == "autonomous" and self.driving and dist < self.obstacle_stop_distance:
                    self.speed = 0.0
                    self.driving = False
                    self._push_log("warn", f"Emergency stop (obstacle at {dist:.2f} m)")
            time.sleep(0.5)

STORE = InMemoryStore()