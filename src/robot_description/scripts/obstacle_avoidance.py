#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class ObstacleAvoidance(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance')
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning
        self.get_logger().info('Obstacle Avoidance Node Started')

    def listener_callback(self, msg):
        # Create Twist message
        move_cmd = Twist()

        # LaserScan ranges are usually from right to left (counter-clockwise)
        # We want to check the front area.
        # Assuming 360 samples from -3.14 to 3.14 (full circle)
        
        # Define the front sector indices
        # If samples=360, index 180 is front center (0 radians)
        # We'll check approx +/- 30 degrees around center
        # 30 degrees is approx 30 indices if resolution is 1 degree/index (which it is roughly)
        
        front_ranges = msg.ranges[150:210]
        
        # Filter out "inf" values
        valid_ranges = [r for r in front_ranges if r < float('inf')]
        
        min_distance = float('inf')
        if valid_ranges:
             min_distance = min(valid_ranges)

        if min_distance < 1.0:
            # Obstacle detected - Stop and turn
            move_cmd.linear.x = 0.0
            move_cmd.angular.z = 0.5  # Turn left
            self.get_logger().info(f'Obstacle detected at {min_distance:.2f}m! Turning...')
        else:
            # Clear path - Move forward
            move_cmd.linear.x = 1.0
            move_cmd.angular.z = 0.0
            self.get_logger().info('Path clear. Moving forward.')

        self.publisher_.publish(move_cmd)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidance()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
