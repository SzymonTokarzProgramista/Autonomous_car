from dataclasses import dataclass

@dataclass
class StartDrive:
    mode: str | None = None  # manual | autonomous

@dataclass
class SetSpeed:
    speed: float

@dataclass
class Route:
    waypointIds: list[str]

@dataclass
class AddWaypoint:
    name: str
    x: float
    y: float