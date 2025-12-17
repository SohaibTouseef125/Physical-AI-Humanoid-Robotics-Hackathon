import rclpy
from rclpy.node import Node

from std_msgs.msg import String # Standard ROS 2 String message type

class MinimalPublisher(Node):

    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher_ = self.create_publisher(String, 'topic', 10) # Create a publisher to 'topic'
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = f'Hello ROS 2! Count: {self.i}' # Message content
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"') # Log message
        self.i += 1

def main(args=None):
    rclpy.init(args=args) # Initialize ROS 2

    minimal_publisher = MinimalPublisher()
    rclpy.spin(minimal_publisher) # Keep node alive until Ctrl+C

    # Destroy the node explicitly
    minimal_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
