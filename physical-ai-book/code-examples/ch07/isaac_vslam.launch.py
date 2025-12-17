import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Declare launch arguments
    input_rgb_topic = LaunchConfiguration('input_rgb_topic', default='/camera/image_raw')
    input_imu_topic = LaunchConfiguration('input_imu_topic', default='/imu/data')
    output_odom_topic = LaunchConfiguration('output_odom_topic', default='/visual_slam/odom')
    output_pose_topic = LaunchConfiguration('output_pose_topic', default='/visual_slam/pose')

    return LaunchDescription([
        DeclareLaunchArgument('input_rgb_topic', default_value=input_rgb_topic,
                              description='Input RGB image topic'),
        DeclareLaunchArgument('input_imu_topic', default_value=input_imu_topic,
                              description='Input IMU topic'),
        DeclareLaunchArgument('output_odom_topic', default_value=output_odom_topic,
                              description='Output odometry topic'),
        DeclareLaunchArgument('output_pose_topic', default_value=output_pose_topic,
                              description='Output pose topic'),

        Node(
            package='isaac_ros_visual_slam',
            executable='isaac_ros_visual_slam_node',
            name='visual_slam_node',
            output='screen',
            parameters=[{
                'denoise_input_images': False,
                'rectify_input_images': True,
                'enable_imu_fusion': True,
                'gyro_bias_sigma': 0.0000001,
                'accel_bias_sigma': 0.0000001,
                'calibration_frequency': 200.0,
                'imu_integration_sigma': 0.0001,
                'dense_point_cloud_enable': True,
                'dense_point_cloud_decimation': 4,
                'map_frame': 'map',
                'odom_frame': 'odom',
                'base_frame': 'base_link',
                'enable_localization_n_mapping': True,
                'ros_camera_topic': input_rgb_topic,
                'ros_imu_topic': input_imu_topic,
                'ros_odom_frame': output_odom_topic,
                'ros_pose_frame': output_pose_topic,
            }],
            remappings=[
                ('rgb/image', input_rgb_topic),
                ('imu', input_imu_topic),
                ('visual_slam/odom', output_odom_topic),
                ('visual_slam/pose', output_pose_topic),
            ]
        ),
    ])
