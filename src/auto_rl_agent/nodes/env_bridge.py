#!/usr/bin/env python3
import rclpy, numpy as np, time
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_srvs.srv import Empty

class EnvBridge(Node):
    def __init__(self):
        super().__init__('env_bridge')
        self.scan = None
        self.done = False
        self.sub = self.create_subscription(LaserScan, '/rl/scan', self.cb_scan, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel_rl', 10)
        self.reset_cli = self.create_client(Empty, '/gazebo/reset_simulation')  # albo własny reset
        self.d_stop = 0.40
        self.v_max = 0.4; self.w_max = 1.5
        self.last_omega = 0.0

    def cb_scan(self, msg): self.scan = np.array(msg.ranges, dtype=np.float32)

    def get_obs(self):
        while self.scan is None: rclpy.spin_once(self, timeout_sec=0.01)
        return self.scan.copy()

    def step(self, action):
        v = float(np.clip(action[0], 0.0, 1.0)) * self.v_max
        w = float(np.clip(action[1], -1.0, 1.0)) * self.w_max
        tw = Twist(); tw.linear.x = v; tw.angular.z = w
        self.pub.publish(tw)

        # Poczekaj jedną iterację symulacji
        rclpy.spin_once(self, timeout_sec=0.05)
        obs = self.get_obs()
        d_min = float(np.min(obs))
        progress = v * 0.05  # przybliżony postęp
        smooth = -0.03*abs(w) - 0.01*((w - self.last_omega)**2)
        self.last_omega = w
        collide = d_min < 0.08
        safemargin = 0.3 * np.clip(d_min, 0.0, 0.7)
        reward = progress + safemargin + smooth - (50.0 if collide else 0.0)
        done = collide
        info = {}
        return obs, reward, done, info

    def reset(self):
        if not self.reset_cli.service_is_ready():
            self.reset_cli.wait_for_service(2.0)
        self.reset_cli.call_async(Empty.Request())
        time.sleep(0.2)
        self.last_omega = 0.0
        return self.get_obs()
