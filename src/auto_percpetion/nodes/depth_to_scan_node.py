#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import numpy as np
from sensor_msgs.msg import Image, LaserScan
from cv_bridge import CvBridge

class DepthToScan(Node):
    def __init__(self):
        super().__init__('depth_to_scan')
        self.bridge = CvBridge()
        self.declare_parameter('num_beams', 32)
        self.declare_parameter('fov', 1.047)  # ~60 deg
        self.declare_parameter('d_max', 3.5)
        self.declare_parameter('d_min', 0.05)
        self.num_beams = self.get_parameter('num_beams').value
        self.fov = self.get_parameter('fov').value
        self.d_max = self.get_parameter('d_max').value
        self.d_min = self.get_parameter('d_min').value

        self.sub = self.create_subscription(Image, '/camera/image_raw', self.cb_img, 10)
        self.pub = self.create_publisher(LaserScan, '/rl/scan', 10)

    def cb_img(self, msg: Image):
        # Jeśli depth: encoding32FC1; jeśli RGB — tu wstawić przewidywanie głębi (ONNX)
        cv = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')
        if cv.dtype != np.float32:  # symulacja RGB? tu można zawołać model głębi; skracam:
            cv = self.rgb_to_fake_depth(cv)  # placeholder: do podmiany na model

        H, W = cv.shape[:2]
        mid = cv[H//3*2 : H, :]  # dolny pas
        # Dzielimy FOV na wiązki i bierzemy minimum w sektorze
        cols_per_beam = max(1, W // self.num_beams)
        ranges = []
        for i in range(self.num_beams):
            seg = mid[:, i*cols_per_beam : (i+1)*cols_per_beam]
            d = float(np.nanmin(seg))
            if not np.isfinite(d): d = self.d_max
            d = np.clip(d, self.d_min, self.d_max)
            ranges.append(d)

        scan = LaserScan()
        scan.header = msg.header
        scan.angle_min = -self.fov/2
        scan.angle_max =  self.fov/2
        scan.angle_increment = self.fov / self.num_beams
        scan.range_min = self.d_min
        scan.range_max = self.d_max
        scan.ranges = ranges
        self.pub.publish(scan)

    def rgb_to_fake_depth(self, rgb):
        # TODO: podmień na ONNX Runtime / Depth-Anything-tiny
        # Póki co stała "daleko", by pipeline działał
        return np.full((rgb.shape[0], rgb.shape[1]), 2.0, dtype=np.float32)

def main():
    rclpy.init(); rclpy.spin(DepthToScan()); rclpy.shutdown()
if __name__ == '__main__': main()
