import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # Get the launch directory for nav2_bringup
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    
    # Path to our custom Nav2 parameters file
    params_file = os.path.join(
        get_package_share_directory('my_ros2_pkg'), # Assuming my_ros2_pkg contains this config
        'config', # Assuming config directory inside my_ros2_pkg
        'humanoid_nav2_params.yaml'
    )

    # Declare arguments
    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=params_file,
        description='Full path to the Nav2 parameters file'
    )
    declare_map_file_cmd = DeclareLaunchArgument(
        'map',
        default_value=os.path.join(get_package_share_directory('my_ros2_pkg'), 'maps', 'simple_map.yaml'), # Placeholder map
        description='Full path to map file to load'
    )

    # Include the Nav2 bringup launch file
    nav2_launch_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'map': LaunchConfiguration('map'),
            'use_sim_time': 'True',
            'params_file': LaunchConfiguration('params_file'),
            'autostart': 'True',
        }.items()
    )

    # You would typically have a node here that translates Nav2 output
    # (e.g., /cmd_vel or path) into humanoid joint commands.
    # For a humanoid, this is complex and beyond a simple placeholder.
    # It would involve inverse kinematics and inverse dynamics.

    return LaunchDescription([
        declare_params_file_cmd,
        declare_map_file_cmd,
        nav2_launch_cmd
    ])
