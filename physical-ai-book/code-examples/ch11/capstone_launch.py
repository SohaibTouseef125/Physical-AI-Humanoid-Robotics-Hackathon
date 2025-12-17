import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from ament_index_python.packages import get_package_share_directory
from launch_ros.actions import Node

def generate_launch_description():
    # Declare common arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    namespace = LaunchConfiguration('namespace', default='robot') # For multi-robot systems

    # Get paths to required packages
    my_ros2_pkg_dir = get_package_share_directory('my_ros2_pkg')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    # Path to our humanoid URDF
    # Assuming humanoid.urdf.xacro is in my_ros2_pkg/urdf/
    humanoid_urdf_path = os.path.join(my_ros2_pkg_dir, 'urdf', 'humanoid.urdf.xacro')

    # Robot State Publisher
    robot_state_publisher_cmd = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': Command(['xacro ', humanoid_urdf_path]),
                     'use_sim_time': use_sim_time}],
        remappings=[('/robot_description', '/'+namespace+'/robot_description')]
    )

    # Isaac ROS VSLAM Launch (from ch07 examples)
    # This assumes my_ros2_pkg has a launch/isaac_vslam.launch.py
    isaac_vslam_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(my_ros2_pkg_dir, 'launch', 'isaac_vslam.launch.py')),
        launch_arguments={
            'input_rgb_topic': '/'+namespace+'/camera/image_raw',
            'input_imu_topic': '/'+namespace+'/imu/data',
            'output_odom_topic': '/'+namespace+'/visual_slam/odom',
            'output_pose_topic': '/'+namespace+'/visual_slam/pose',
        }.items()
    )

    # Nav2 Bringup Launch (from ch08 examples)
    # Assuming my_ros2_pkg has config/humanoid_nav2_params.yaml and maps/my_env_map.yaml
    humanoid_nav2_params_path = os.path.join(my_ros2_pkg_dir, 'config', 'humanoid_nav2_params.yaml')
    humanoid_map_path = os.path.join(my_ros2_pkg_dir, 'maps', 'my_env_map.yaml') # Placeholder map file

    nav2_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')),
        launch_arguments={
            'map': humanoid_map_path,
            'use_sim_time': use_sim_time,
            'params_file': humanoid_nav2_params_path,
            'autostart': 'True',
            'namespace': namespace,
        }.items()
    )

    # Whisper Node Launch (from ch09 examples)
    # Assuming my_ros2_pkg contains whisper_node.py executable
    whisper_node_cmd = Node(
        package='my_ros2_pkg', 
        executable='whisper_node',
        name='whisper_transcription_node',
        output='screen',
        parameters=[{'model_name': 'base'}],
        remappings=[('/voice_commands', '/'+namespace+'/voice_commands')]
    )

    # LLM Task Planner Node Launch (from ch10 examples)
    # Assuming my_ros2_pkg contains llm_task_planner_node.py executable
    llm_task_planner_node_cmd = Node(
        package='my_ros2_pkg', 
        executable='llm_task_planner_node',
        name='llm_task_planner_node',
        output='screen',
        parameters=[{'llm_api_endpoint': 'http://your_llm_api_endpoint', 
                     'robot_capabilities_description': '...'
                    }],
        remappings=[('/voice_commands', '/'+namespace+'/voice_commands'),
                    ('/robot_task_plan', '/'+namespace+'/robot_task_plan')]
    )

    # Placeholder Robot Controller Node (to be implemented more fully)
    # This node would subscribe to /robot_task_plan and execute commands
    # by interacting with Nav2 and any manipulation/locomotion systems.
    robot_controller_cmd = Node(
        package='my_ros2_pkg', # Replace with your robot controller package
        executable='robot_controller_node', # Replace with your robot controller executable
        name='robot_controller_node',
        output='screen',
        remappings=[('/robot_task_plan', '/'+namespace+'/robot_task_plan')]
    )


    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true', description='Use simulation (Gazebo) clock if true'),
        DeclareLaunchArgument('namespace', default_value='robot', description='Namespace for the robot nodes'),
        robot_state_publisher_cmd,
        isaac_vslam_cmd,
        nav2_cmd,
        whisper_node_cmd,
        llm_task_planner_node_cmd,
        robot_controller_cmd,
    ])
