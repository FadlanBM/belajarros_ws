#!/usr/bin/env python3.10
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from geometry_msgs.msg import TwistStamped
from rclpy.qos import QoSProfile

class SimpleJoystickTeleop(Node):

    def __init__(self):
        super().__init__('simple_joystick_teleop')
        
        # Parameters
        self.declare_parameter('deadman_button', 5) # Default to RB/R1
        self.declare_parameter('axis_linear_x', 1)  # Default to Left Stick Up/Down
        self.declare_parameter('axis_angular_z', 3) # Default to Right Stick Left/Right
        self.declare_parameter('scale_linear_x', 1.0)
        self.declare_parameter('scale_angular_z', 1.0)
        
        self.deadman_button_idx = self.get_parameter('deadman_button').value
        self.axis_linear_x = self.get_parameter('axis_linear_x').value
        self.axis_angular_z = self.get_parameter('axis_angular_z').value
        self.scale_linear_x = self.get_parameter('scale_linear_x').value
        self.scale_angular_z = self.get_parameter('scale_angular_z').value

        # State
        self.enabled = False
        self.last_button_state = 0

        # Publishers/Subscribers
        self.sub_joy = self.create_subscription(Joy, 'joy', self.joy_callback, QoSProfile(depth=10))
        self.pub_cmd_vel = self.create_publisher(TwistStamped, 'bumperbot_controller/cmd_vel', 10)
        
        self.get_logger().info("Simple Joystick Teleop Started. Press Button %d to toggle control." % self.deadman_button_idx)

    def joy_callback(self, msg):
        # Toggle logic on rising edge
        current_button_state = msg.buttons[self.deadman_button_idx]
        
        if current_button_state == 1 and self.last_button_state == 0:
            self.enabled = not self.enabled
            if self.enabled:
                self.get_logger().info("Teleop ENABLED")
            else:
                self.get_logger().info("Teleop DISABLED")
                # Stop robot immediately when disabled
                self.publish_zero_vel(msg.header)
        
        self.last_button_state = current_button_state

        if self.enabled:
            twist = TwistStamped()
            twist.header = msg.header
            twist.twist.linear.x = self.scale_linear_x * msg.axes[self.axis_linear_x]
            twist.twist.angular.z = self.scale_angular_z * msg.axes[self.axis_angular_z]
            self.pub_cmd_vel.publish(twist)

    def publish_zero_vel(self, header):
        twist = TwistStamped()
        twist.header = header
        twist.twist.linear.x = 0.0
        twist.twist.angular.z = 0.0
        self.pub_cmd_vel.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = SimpleJoystickTeleop()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
