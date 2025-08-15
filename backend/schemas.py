from marshmallow import Schema, fields, validate

class StatusSchema(Schema):
    driving = fields.Bool(required=True)
    mode = fields.String(required=True, validate=validate.OneOf(["manual","autonomous"]))
    speed = fields.Float(required=True)
    speedLimit = fields.Float(required=True)
    battery = fields.Float(required=True)
    pose = fields.Dict(required=True)
    routeActive = fields.Bool(required=True)
    obstacleStopDistance = fields.Float(required=True)

class StartSchema(Schema):
    mode = fields.String(validate=validate.OneOf(["manual","autonomous"]))

class SpeedSchema(Schema):
    speed = fields.Float(required=True, validate=validate.Range(min=0, max=1))

class RouteSchema(Schema):
    waypointIds = fields.List(fields.String(), required=True)

class WaypointSchema(Schema):
    id = fields.String(dump_only=True)
    name = fields.String(required=True)
    x = fields.Float(required=True)
    y = fields.Float(required=True)

class WaypointListSchema(Schema):
    items = fields.List(fields.Nested(WaypointSchema))

class ConfigSchema(Schema):
    speedLimit = fields.Float()
    obstacleStopDistance = fields.Float()

class SensorsSchema(Schema):
    ultrasonic = fields.Float()
    imu = fields.Dict()
    camera = fields.Dict()

class LogsQuery(Schema):
    limit = fields.Integer(missing=50)

class LogsList(Schema):
    items = fields.List(fields.Dict())