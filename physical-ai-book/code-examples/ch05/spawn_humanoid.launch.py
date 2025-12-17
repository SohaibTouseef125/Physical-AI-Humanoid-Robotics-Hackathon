import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch.conditions import IfCondition

def generate_launch_description():

    # Argument for Rviz visualization
    use_rviz = LaunchConfiguration('use_rviz')
    declare_use_rviz_cmd = DeclareLaunchArgument(
        name='use_rviz',
        default_value='True',
        description='Whether to start Rviz2'
    )

    # Get path to your URDF file
    # Assuming humanoid.urdf is in physical-ai-book/code-examples/ch04/
    urdf_file_path = os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ch04')),
        'humanoid.urdf.xacro' # Changed to .urdf.xacro
    )

    # Robot State Publisher node
    # It will process the xacro and publish to /robot_description topic
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': Command(['xacro ', urdf_file_path])}]
    )

    # Gazebo launch
    # ... (gazebo_launch_file_path is not directly used here for starting Gazebo,
    # it's just a path variable)

    # Spawn robot in Gazebo from the /robot_description topic
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'humanoid_robot',
                   '-topic', 'robot_description', # Changed from -file to -topic
                   '-x', '0', '-y', '0', '-z', '1.0'],
        output='screen'
    )

    # Rviz2 node
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        condition=IfCondition(use_rviz)
    )

    return LaunchDescription([
        declare_use_rviz_cmd,
        robot_state_publisher_node,
        spawn_entity_node,
        # We start Gazebo server and client via the gazebo.launch.py from gazebo_ros
        # and include our empty_world.world
        Node(
            package='gazebo_ros',
            executable='gazebo_ros',
            arguments=['-r', os.path.join(os.path.dirname(__file__), 'empty.world')],
            output='screen'
        ),
        rviz_node
    ])
