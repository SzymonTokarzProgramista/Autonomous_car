#!/usr/bin/env python3
import rclpy, numpy as np, onnxruntime as ort
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class PolicyNode(Node):
    def __init__(self):
        super().__init__('policy_node')
        self.declare_parameter('model_path', '/home/pi/policy.onnx')
        self.v_max = 0.4; self.w_max = 1.5
        self.scan = None
        self.pub = self.create_publisher(Twist, '/cmd_vel_rl', 10)
        self.sub = self.create_subscription(LaserScan, '/rl/scan', self.cb, 10)
        self.sess = ort.InferenceSession(self.get_parameter('model_path').value, providers=['CPUExecutionProvider'])

    def cb(self, scan):
        self.scan = np.array(scan.ranges, dtype=np.float32)
        obs = self.scan[None, :]
        out = self.sess.run(None, {'input': obs})[0]  # zakładane wejście: [1, N], wyjście: [1,2] w [-1,1]
        a = np.tanh(out[0])
        v = float(np.clip(a[0], 0.0, 1.0))*self.v_max
        w = float(np.clip(a[1], -1.0, 1.0))*self.w_max
        tw = Twist(); tw.linear.x = v; tw.angular.z = w
        self.pub.publish(tw)

def main(): rclpy.init(); rclpy.spin(PolicyNode()); rclpy.shutdown()
if __name__=='__main__': main()
