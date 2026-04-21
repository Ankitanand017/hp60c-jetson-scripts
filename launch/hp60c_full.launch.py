"""
Full launch: HP60C camera + object detection node.
Run RViz separately with:  ros2 run rviz2 rviz2 -d ~/Desktop/ankit/rviz/hp60c.rviz
"""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    camera = Node(
        namespace='ascamera_hp60c',
        package='ascamera',
        executable='ascamera_node',
        respawn=True,
        output='screen',
        parameters=[
            {'usb_bus_no': -1},
            {'usb_path': 'null'},
            {'confiPath': '/home/ankit/hp60c_ws/src/ascamera/configurationfiles'},
            {'color_pcl': False},
            {'pub_tfTree': True},
            {'depth_width': 640},
            {'depth_height': 480},
            {'rgb_width': 640},
            {'rgb_height': 480},
            {'fps': 25},
        ],
    )

    detection = Node(
        package='yahboomcar_visual',
        executable='object_detection_node',
        output='screen',
    )

    return LaunchDescription([camera, detection])
