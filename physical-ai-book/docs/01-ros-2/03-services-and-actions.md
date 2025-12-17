# Chapter 3: ROS 2 Services and Actions

In the previous chapter, we explored ROS 2 Nodes and Topics, which provide an asynchronous, publish-subscribe mechanism for continuous data flow. While topics are excellent for streaming data, sometimes you need a direct request-response communication pattern, or a way to handle long-running, goal-oriented tasks with feedback. This is where **Services** and **Actions** come in.

## 1. ROS 2 Services: Request-Response Communication

ROS 2 Services enable nodes to offer functionalities that other nodes can call. It's a synchronous, one-to-one communication pattern where a client sends a request to a service, and the service processes the request and sends back a response. The client typically blocks (waits) until it receives the response.

**Key characteristics of Services:**

*   **Synchronous**: The client waits for the response before continuing its execution.
*   **Request-Response**: A client sends a request message, and the service sends back a response message.
*   **Service Definition**: Services are defined by a pair of message types: one for the request and one for the response. These define the structure of the data exchanged.
*   **Client**: A node that sends a request to a service.
*   **Server**: A node that implements the service and sends back a response.

## 2. "Add Two Integers" Example: Service and Client

Let's create a simple service that takes two integers as a request and returns their sum as a response.

### Define the Service Interface

First, we need to define the service interface. Create a new directory for custom interfaces in your ROS 2 package:

```bash
cd ~/ros2_ws/src/my_ros2_pkg
mkdir srv
```

Now, create a file `~/ros2_ws/src/my_ros2_pkg/srv/AddTwoInts.srv` with the following content:

```
int64 a
int64 b
---
int64 sum
```
This defines a service named `AddTwoInts` that takes two `int64` (a and b) and returns one `int64` (sum).

### Update `package.xml` and `CMakeLists.txt`

You need to declare the custom service interface in your package.

**Edit `~/ros2_ws/src/my_ros2_pkg/package.xml`**:
Add these lines inside the `<build_depends>`, `<exec_depends>`, and `<build_type>` tags respectively.

```xml
<build_depend>rosidl_default_generators</build_depend>
<exec_depend>rosidl_default_runtime</exec_depend>
<member_of_group>rosidl_interface_packages</member_of_group>
```

**Edit `~/ros2_ws/src/my_ros2_pkg/CMakeLists.txt`**:
Add these lines:

```cmake
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/AddTwoInts.srv"
)
```

### Service Server Node (`add_two_ints_server.py`)

Create a file `~/ros2_ws/src/my_ros2_pkg/my_ros2_pkg/add_two_ints_server.py` with the following content:

```python
import rclpy
from rclpy.node import Node

from my_ros2_pkg.srv import AddTwoInts # Import our custom service interface

class AddTwoIntsService(Node):

    def __init__(self):
        super().__init__('add_two_ints_server')
        self.srv = self.create_service(AddTwoInts, 'add_two_ints', self.add_two_ints_callback)
        self.get_logger().info('Add two ints service started.')

    def add_two_ints_callback(self, request, response):
        response.sum = request.a + request.b
        self.get_logger().info(f'Incoming request: a={request.a}, b={request.b}')
        self.get_logger().info(f'Sending response: sum={response.sum}')
        return response

def main(args=None):
    rclpy.init(args=args)

    add_two_ints_service = AddTwoIntsService()
    rclpy.spin(add_two_ints_service)

    add_two_ints_service.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Service Client Node (`add_two_ints_client.py`)

Create a file `~/ros2_ws/src/my_ros2_pkg/my_ros2_pkg/add_two_ints_client.py` with the following content:

```python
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
```

### Update `setup.py`

You need to tell ROS 2 about the new executable scripts. Edit `~/ros2_ws/src/my_ros2_pkg/setup.py` and add the new entry points:

```python
# ... (rest of the file) ...
    entry_points={
        'console_scripts': [
            'talker = my_ros2_pkg.talker:main',
            'listener = my_ros2_pkg.listener:main',
            'add_two_ints_server = my_ros2_pkg.add_two_ints_server:main',
            'add_two_ints_client = my_ros2_pkg.add_two_ints_client:main',
        ],
    },
)
```

### Build and Run

After updating `package.xml`, `CMakeLists.txt`, and `setup.py`, you need to rebuild your package.

```bash
# Build your package from the workspace root
cd ~/ros2_ws
colcon build --packages-select my_ros2_pkg

# Source the workspace setup file (after build)
source install/setup.bash
```

Now, run the server in one terminal and the client in another:

*   **In Terminal 1 (Service Server):**
    ```bash
    ros2 run my_ros2_pkg add_two_ints_server
    ```

*   **In Terminal 2 (Service Client):**
    ```bash
    ros2 run my_ros2_pkg add_two_ints_client 5 7
    ```
    (Replace 5 and 7 with any integers you wish to add.)

You should see the server logging the incoming request and sending a response, and the client logging the received sum, demonstrating successful request-response communication.

## 3. ROS 2 Actions: Goal-Oriented Tasks with Feedback

While Services are great for simple, synchronous operations, Actions are designed for long-running, goal-oriented tasks that may take a significant amount of time to complete. They provide periodic feedback on the progress of the task and allow for preemption (cancelling an ongoing task).

**Key characteristics of Actions:**

*   **Goal**: The desired outcome of the action (e.g., "move robot to (x, y) coordinates").
*   **Feedback**: Periodic updates on the progress of the action (e.g., "robot is at (x', y')").
*   **Result**: The final outcome of the action once it's completed (e.g., "robot reached (x, y) successfully").
*   **Action Definition**: Similar to services, actions are defined by a set of three message types: Goal, Result, and Feedback.
*   **Action Client**: Sends a goal, receives feedback, and eventually a result.
*   **Action Server**: Receives a goal, executes the task, sends feedback, and returns a result.

Actions are more complex to implement than services, but they are crucial for robust navigation, manipulation, and other complex behaviors in robotics. We will explore actions in more detail in later chapters when we deal with tasks like robot navigation and precise manipulation.

## Conclusion

ROS 2 Services and Actions provide powerful communication paradigms for different interaction needs in a robotic system. Services are ideal for immediate request-response operations, while Actions are suited for complex, long-running tasks requiring status feedback. Understanding these mechanisms is vital for building sophisticated and reactive robot applications.