import sys
import rclpy
from rclpy.node import Node

from my_ros2_pkg.srv import AddTwoInts # Import our custom service interface

class AddTwoIntsClient(Node):

    def __init__(self):
        super().__init__('add_two_ints_client')
        self.cli = self.create_client(AddTwoInts, 'add_two_ints')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.req = AddTwoInts.Request()

    def send_request(self, a, b):
        self.req.a = a
        self.req.b = b
        self.future = self.cli.call_async(self.req)

def main(args=None):
    rclpy.init(args=args)

    add_two_ints_client = AddTwoIntsClient()
    
    # Get numbers from command line arguments
    if len(sys.argv) == 3:
        a = int(sys.argv[1])
        b = int(sys.argv[2])
    else:
        add_two_ints_client.get_logger().error('Usage: ros2 run my_ros2_pkg add_two_ints_client <int_a> <int_b>')
        rclpy.shutdown()
        sys.exit(1)

    add_two_ints_client.send_request(a, b)

    while rclpy.ok():
        rclpy.spin_once(add_two_ints_client)
        if add_two_ints_client.future.done():
            try:
                response = add_two_ints_client.future.result()
            except Exception as e:
                add_two_ints_client.get_logger().error(f'Service call failed: {e}')
            else:
                add_two_ints_client.get_logger().info(
                    f'Result of add_two_ints: {response.sum}')
            break

    add_two_ints_client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
