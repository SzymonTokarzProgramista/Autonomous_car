#!/usr/bin/env python3
import rclpy, serial, time
from rclpy.node import Node
from geometry_msgs.msg import Twist

class UARTBridge(Node):
    def __init__(self):
        super().__init__('uart_bridge')
        self.declare_parameter('port','/dev/ttyUSB0')
        self.declare_parameter('baud',115200)
        self.ser = serial.Serial(self.get_parameter('port').value, self.get_parameter('baud').value, timeout=0.01)
        self.sub = self.create_subscription(Twist, '/cmd_vel_safe', self.cb, 10)

    def cb(self, cmd: Twist):
        # Prosty protokół: CMD V=... W=... TS=... *CRC
        ts = int(time.time()*1000)
        msg = f"CMD V={cmd.linear.x:.3f} W={cmd.angular.z:.3f} TS={ts}"
        crc = (sum(bytearray(msg,'ascii')) & 0xFF)
        line = f"{msg} *{crc:02X}\n"
        try: self.ser.write(line.encode('ascii'))
        except Exception as e: self.get_logger().error(str(e))

def main(): rclpy.init(); rclpy.spin(UARTBridge()); rclpy.shutdown()
if __name__=='__main__': main()
