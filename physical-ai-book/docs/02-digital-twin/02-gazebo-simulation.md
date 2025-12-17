# Chapter 5: Simulating in Gazebo

Once you have a robot model described in URDF (or xacro), the next logical step is to bring it to life in a simulated environment. **Gazebo** is a powerful 3D robot simulator that is widely used in the robotics community. It allows you to accurately simulate complex robots in various environments, applying realistic physics, generating sensor data, and testing control algorithms.

## 1. Why Simulate?

Simulation offers numerous advantages in robot development:

*   **Safety**: Test complex behaviors without risking damage to expensive hardware or injury to people.
*   **Cost-effectiveness**: Reduce development costs by prototyping in simulation before building physical hardware.
*   **Speed**: Faster iteration cycles than working with physical robots.
*   **Reproducibility**: Easily recreate scenarios and experiments.
*   **Access to Data**: Access internal states and sensor data that might be difficult to obtain from a real robot.

## 2. Gazebo and ROS 2 Integration

Gazebo is tightly integrated with ROS 2, allowing for seamless communication between your ROS 2 nodes and the simulated robot. The `ros-humble-gazebo-ros-pkgs` package (which you installed in the [Software Installation Guide](../appendix/02-software-installation.md)) provides the necessary bridges between Gazebo and ROS 2.

## 3. Spawning Your URDF Model in Gazebo

To load your URDF model into a Gazebo world, you typically use a ROS 2 launch file. A launch file allows you to start multiple nodes (like Gazebo itself, `robot_state_publisher`, and potentially your own control nodes) with a single command.

Here's a basic overview of the steps involved:

1.  **Create a ROS 2 Package for Gazebo Launch Files**: It's good practice to keep your simulation-related files (URDFs, world files, launch files) organized within a ROS 2 package.
2.  **Define a Gazebo World File (optional but recommended)**: A `.world` file (XML format) defines the environment for your simulation, including terrain, objects, lights, and custom plugins. For a simple robot, you might start with an empty world or a basic ground plane.
3.  **Use `robot_state_publisher`**: This ROS 2 node reads your URDF file and publishes the robot's joint states as a TF (Transformation) tree, which is essential for `rviz2` and other ROS 2 tools to understand the robot's kinematic structure.
4.  **Launch Gazebo and Spawn the Model**: Use a launch file to:
    *   Start the Gazebo simulation (e.g., `gzserver` for the physics server and `gzclient` for the GUI).
    *   Load your URDF model into Gazebo.
    *   Start the `robot_state_publisher` node.

### Example Launch File (Conceptual)

Let's assume you have a ROS 2 package called `humanoid_description` with your `humanoid.urdf` (or `humanoid.urdf.xacro`) file.

Create a launch file, e.g., `display_humanoid.launch.py` in `humanoid_description/launch/`:

```python
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node

def generate_launch_description():

    # Get URDF via xacro
    robot_description_path = os.path.join(
        get_package_share_directory('humanoid_description'),
        'urdf',
        'humanoid.urdf.xacro') # Assuming you are using xacro

    robot_description_content = Command(['xacro ', robot_description_path])

    # Robot State Publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': robot_description_content}],
        output='screen'
    )

    # Joint State Publisher GUI (optional, for manual control in Rviz)
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen'
    )

    # Rviz2 (optional, for visualization)
    rviz_config_path = os.path.join(
        get_package_share_directory('humanoid_description'),
        'rviz',
        'display.rviz' # Assuming you have an Rviz config
    )
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )

    return LaunchDescription([
        robot_state_publisher_node,
        joint_state_publisher_gui_node, # Only if you want GUI control
        rviz_node # Only if you want Rviz visualization
    ])
```

*Note: This launch file is primarily for visualizing the URDF in `rviz2` and manually manipulating its joints. For full Gazebo simulation, you would typically use `ros_gz_sim` packages and specific Gazebo launch commands.*

## 4. Gazebo Plugins: Bringing Life to the Simulation

Gazebo's power comes from its extensive plugin system. You can attach various plugins to your robot model or the world to:

*   **Simulate Sensors**: Camera, LiDAR, IMU (Inertial Measurement Unit), contact sensors.
*   **Control Joints**: Interface with ROS 2 controllers to move robot joints.
*   **Apply Forces**: Interact with the environment.
*   **Simulate Grippers**: Enable interaction with objects.

These plugins often expose ROS 2 interfaces (topics, services) that your control nodes can interact with. For example, a camera plugin will publish image data to a ROS 2 topic, which your image processing node can subscribe to.

In the next section, we will delve into creating a Gazebo world, spawning our humanoid model, and attaching basic simulated sensors to it, leveraging Gazebo's plugin capabilities.

## 5. Validating Simulated Sensor Output

After adding sensors to your URDF and configuring them in Gazebo, it's crucial to verify that they are publishing data correctly on their respective ROS 2 topics. This ensures your perception systems will receive the expected input.

### Running the Simulation and Checking Topics

First, ensure you have built your ROS 2 workspace (which should contain your `humanoid_description` package with the URDF and launch files) and sourced its `setup.bash` file.

1.  **Launch the Gazebo Simulation with Your Humanoid Model**:
    Use the launch file we created in `code-examples/ch05/` to start Gazebo and spawn your robot.
    ```bash
    cd ~/ros2_ws
    source install/setup.bash # If not already sourced
    ros2 launch my_ros2_pkg spawn_humanoid.launch.py # Assuming my_ros2_pkg contains your launch file
    ```
    This command should open Gazebo with your humanoid robot visible.

2.  **Verify ROS 2 Topics**:
    Open a new terminal and use ROS 2 command-line tools to inspect the published topics.

    *   **List all active ROS 2 topics**:
        ```bash
        ros2 topic list
        ```
        You should see topics related to your IMU and camera sensors. Based on our `humanoid.gazebo.xacro` configuration, you should expect to see topics like `/imu/data` and `/camera/image_raw`.

    *   **Check IMU data**:
        To see if the IMU is publishing data, echo its topic:
        ```bash
        ros2 topic echo /imu/data
        ```
        You should observe a continuous stream of IMU data (angular velocity, linear acceleration, and orientation).

    *   **Check Camera image data**:
        To check if the camera is publishing images, you can use `rqt_image_view` or simply echo the topic to see if messages are flowing (though echoing image data directly will not be human-readable).
        ```bash
        ros2 topic echo /camera/image_raw
        ```
        For a visual check, use `rqt_image_view`:
        ```bash
        rqt_image_view /camera/image_raw
        ```
        This should open a GUI displaying the camera feed from your simulated robot.

If you can see data streaming from `/imu/data` and a live image feed in `rqt_image_view` from `/camera/image_raw`, then your simulated sensors are working correctly. This forms the basis for developing your robot's perception capabilities, which we will explore in the next module.