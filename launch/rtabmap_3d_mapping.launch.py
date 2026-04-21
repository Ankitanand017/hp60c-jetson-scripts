"""
RTAB-Map 3D mapping with HP60C RGB-D camera.
Builds a persistent 3D point cloud map + 2D occupancy grid as you move camera.

Requirements:
  sudo apt install ros-humble-rtabmap-ros

Run:
  source ~/Desktop/ankit/setup_env.sh
  ros2 launch ~/Desktop/ankit/launch/rtabmap_3d_mapping.launch.py
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    localization = LaunchConfiguration('localization', default='false')

    rtabmap = Node(
        package='rtabmap_slam',
        executable='rtabmap',
        output='screen',
        parameters=[{
            'frame_id':            'ascamera_hp60c_camera_link_0',
            'subscribe_depth':     True,
            'subscribe_rgb':       True,
            'subscribe_scan':      False,
            'use_action_for_goal': True,
            'Rtabmap/DetectionRate':    '2',
            'Mem/IncrementalMemory':    'true',
            'Mem/InitWMWithAllNodes':   LaunchConfiguration('localization'),
            'RGBD/AngularUpdate':       '0.01',
            'RGBD/LinearUpdate':        '0.01',
            'RGBD/OptimizeFromGraphEnd':'false',
            'Reg/Force3DoF':            'false',
            'Vis/MinInliers':           '12',
        }],
        remappings=[
            ('rgb/image',         '/ascamera_hp60c/camera_publisher/rgb0/image'),
            ('rgb/camera_info',   '/ascamera_hp60c/camera_publisher/rgb0/camera_info'),
            ('depth/image',       '/ascamera_hp60c/camera_publisher/depth0/image_raw'),
            ('depth/camera_info', '/ascamera_hp60c/camera_publisher/depth0/camera_info'),
        ],
        arguments=['--delete_db_on_start'],
    )

    rtabmap_viz = Node(
        package='rtabmap_viz',
        executable='rtabmap_viz',
        output='screen',
        parameters=[{
            'frame_id':        'ascamera_hp60c_camera_link_0',
            'subscribe_depth': True,
            'subscribe_rgb':   True,
        }],
        remappings=[
            ('rgb/image',         '/ascamera_hp60c/camera_publisher/rgb0/image'),
            ('rgb/camera_info',   '/ascamera_hp60c/camera_publisher/rgb0/camera_info'),
            ('depth/image',       '/ascamera_hp60c/camera_publisher/depth0/image_raw'),
            ('depth/camera_info', '/ascamera_hp60c/camera_publisher/depth0/camera_info'),
        ],
    )

    return LaunchDescription([
        DeclareLaunchArgument('localization', default_value='false',
                              description='false=mapping, true=localization only'),
        rtabmap,
        rtabmap_viz,
    ])
