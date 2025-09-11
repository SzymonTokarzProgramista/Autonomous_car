#!/usr/bin/env python3
import rclpy, numpy as np
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class SafetyShield(Node):
    def __init__(self):
        super().__init__('safety_shield')
        self.d_stop=0.40; self.d_slow=0.70; self.v_max=0.4
        self.scan=None; self.last_cmd=Twist()
        self.sub_s = self.create_subscription(LaserScan,'/rl/scan',self.cb_scan,10)
        self.sub_c = self.create_subscription(Twist,'/cmd_vel_rl',self.cb_cmd,10)
        self.pub   = self.create_publisher(Twist,'/cmd_vel_safe',10)

    def cb_scan(self, s): self.scan = np.array(s.ranges, dtype=np.float32)

    def cb_cmd(self, cmd: Twist):
        if self.scan is None: 
            self.pub.publish(cmd); return
        dmin = float(np.min(self.scan))
        out = Twist(); out.angular.z = cmd.angular.z
        if dmin < self.d_stop:           # pełne hamowanie
            out.linear.x = 0.0; out.angular.z = 0.0
        elif dmin < self.d_slow:         # liniowe zwalnianie
            scale = (dmin - self.d_stop) / (self.d_slow - self.d_stop)
            out.linear.x = max(0.0, min(cmd.linear.x, self.v_max*scale))
        else:
            out.linear.x = cmd.linear.x
        self.pub.publish(out)

def main(): rclpy.init(); rclpy.spin(SafetyShield()); rclpy.shutdown()
if __name__=='__main__': main()
