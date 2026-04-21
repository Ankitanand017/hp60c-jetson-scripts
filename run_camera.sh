#!/bin/bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
echo "[HP60C] Starting camera..."
ros2 launch ascamera hp60c.launch.py
