# Chapter 2: ROS 2 Nodes and Topics

In the previous chapter, we introduced the core concepts of ROS 2. Now, let's dive into two of the most fundamental building blocks: **Nodes** and **Topics**. These form the basis of communication and modularity in any ROS 2 system.

## 1. ROS 2 Nodes: The Building Blocks

A ROS 2 Node is essentially an executable process that performs a specific task. Think of it as a single program that does one thing well. By breaking down complex robotic systems into many small, independent nodes, development becomes more manageable, and components can be reused more easily.

**Examples of Nodes:**

*   A node that reads data from a lidar sensor.
*   A node that controls a robot's motors.
*   A node that processes images from a camera.
*   A node that implements a navigation algorithm.

Nodes can be written in various programming languages, with Python and C++ being the most common in ROS 2. Each node typically has a unique name within the ROS 2 graph to distinguish it.

## 2. ROS 2 Topics: The Data Highways

Topics are the primary mechanism for asynchronous, many-to-many communication between ROS 2 nodes. When data needs to be shared continuously, nodes publish data to topics, and other nodes subscribe to those topics to receive the data. This is a **publish-subscribe** communication model.

**Key characteristics of Topics:**

*   **Publisher**: A node that sends data to a topic.
*   **Subscriber**: A node that receives data from a topic.
*   **Message Type**: Each topic is associated with a specific message type, which defines the structure of the data being exchanged. This ensures that publishers and subscribers agree on the format of the information.
*   **Asynchronous**: Publishers send data without waiting for subscribers to acknowledge receipt.
*   **Decoupled**: Publishers and subscribers don't need to know about each other's existence directly. They only need to agree on the topic name and message type.

## 3. "Hello World" Example: Publisher and Subscriber

Let's create a simple "hello world" example with a publisher node that continuously sends a string message, and a subscriber node that receives and prints these messages.

First, create a new ROS 2 package in your workspace (assuming you have a `ros2_ws`):

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python my_ros2_pkg
```

Now, let's create the publisher node.

### Publisher Node (`talker.py`)

Create a file `~/ros2_ws/src/my_ros2_pkg/my_ros2_pkg/talker.py` with the following content:

```python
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
```

### Subscriber Node (`listener.py`)

Create a file `~/ros2_ws/src/my_ros2_pkg/my_ros2_pkg/listener.py` with the following content:

```python
import rclpy
from rclpy.node import Node

from std_msgs.msg import String # Standard ROS 2 String message type

class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('minimal_subscriber')
        self.subscription = self.create_subscription(
            String,
            'topic', # Subscribe to 'topic'
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info(f'I heard: "{msg.data}"') # Log received message

def main(args=None):
    rclpy.init(args=args) # Initialize ROS 2

    minimal_subscriber = MinimalSubscriber()
    rclpy.spin(minimal_subscriber) # Keep node alive until Ctrl+C

    # Destroy the node explicitly
    minimal_subscriber.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Update `setup.py`

You need to tell ROS 2 how to find your executable scripts. Edit `~/ros2_ws/src/my_ros2_pkg/setup.py` and add the entry points:

```python
from setuptools import find_packages, setup

package_name = 'my_ros2_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/my_launch_file.launch.py']), # Example: if you have launch files
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your.email@example.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'talker = my_ros2_pkg.talker:main',
            'listener = my_ros2_pkg.listener:main',
        ],
    },
)
```
*Note: Ensure you replace `my_ros2_pkg.talker:main` and `my_ros2_pkg.listener:main` with the correct path to your files.*

### Build and Run

Now, build your package and then run the nodes:

```bash
# Build your package from the workspace root
cd ~/ros2_ws
colcon build --packages-select my_ros2_pkg

# Source the workspace setup file (after build)
source install/setup.bash

# Run the publisher in one terminal
ros2 run my_ros2_pkg talker

# Run the subscriber in a separate terminal
ros2 run my_ros2_pkg listener
```

You should see the publisher continuously printing "Publishing: 'Hello ROS 2! Count: X'" and the subscriber printing "I heard: 'Hello ROS 2! Count: X'", demonstrating successful communication via a ROS 2 topic.

## Conclusion

Nodes and Topics are the bedrock of ROS 2 communication. Understanding how to create and use them is essential for building any ROS 2 application. In the next chapter, we will explore Services and Actions, which provide different communication patterns for more complex interactions.